import asyncio
from uuid import uuid4

from dotenv import load_dotenv
from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, RetryPolicy, interrupt

load_dotenv()

from minion.agents.db_agent.db_agent import create_db_agent
from minion.agents.operation_agent.operation_agent import (
    create_operation_agent,
    create_operation_client,
)
from minion.agents.rag_agent.rag_agent import create_rag_agent
from minion.agents.supervisor_agent.state import SupervisorState
from minion.agents.supervisor_agent.supervisor_agent import supervisor_node

db_agent = None
rag_agent = None
operation_agent = None

def get_db_agent():
    global db_agent
    if db_agent is None:
        db_agent = create_db_agent()
    return db_agent


def get_rag_agent():
    global rag_agent
    if rag_agent is None:
        rag_agent = create_rag_agent()
    return rag_agent


async def get_operation_agent():
    global operation_agent
    if operation_agent is None:
        tools = await create_operation_client().get_tools()
        operation_agent = create_operation_agent(tools)
    return operation_agent


def build_agent_input(state: SupervisorState) -> str:
    results = state.get("results") or []
    if not results:
        return state["instruction"]

    context = "\n\n".join(
        f"[{item['agent']}]\n{item['output']}" for item in results
    )
    return (
        f"Task: {state['instruction']}\n\n"
        f"Context from previous agents:\n{context}"
    )


def add_result(state: SupervisorState, agent_name: str, output: str) -> dict:
    return {
        "results": [
            *state.get("results", []),
            {"agent": agent_name, "output": output},
        ]
    }


async def db_node(state: SupervisorState) -> dict:
    query = build_agent_input(state)
    response = await asyncio.to_thread(get_db_agent().invoke, {"input": query})
    return add_result(state, "db_agent", response["output"])


async def rag_node(state: SupervisorState) -> dict:
    query = build_agent_input(state)
    response = await get_rag_agent().ainvoke(
        {"messages": [{"role": "user", "content": query}]},
        config={"recursion_limit": 25},
    )
    return add_result(state, "rag_agent", response["messages"][-1].text)


async def resume_operation(agent, op_config: dict, interrupts):
    approval = interrupt(
        {"action_requests": interrupts[0].value["action_requests"]}
    )
    return await agent.ainvoke(
        Command(resume={"decisions": approval["decisions"]}),
        config=op_config,
        version="v2",
    )


async def operation_node(state: SupervisorState, config: RunnableConfig) -> dict:
    agent = await get_operation_agent()
    thread_id = config["configurable"]["thread_id"]
    op_config = {
        "configurable": {"thread_id": f"operations-{thread_id}"},
        "recursion_limit": 25,
    }

    saved_state = await agent.aget_state(op_config)
    if saved_state.interrupts:
        result = await resume_operation(agent, op_config, saved_state.interrupts)
    else:
        query = build_agent_input(state)
        result = await agent.ainvoke(
            {"messages": [{"role": "user", "content": query}]},
            config=op_config,  # type: ignore
            version="v2",
        )

    while result.interrupts:
        result = await resume_operation(agent, op_config, result.interrupts)

    return add_result(
        state, "operation_agent", result.value["messages"][-1].text
    )


def route_next(state: SupervisorState) -> str:
    if state["next"] == "finish":
        return END
    return state["next"]


def build_graph():
    workflow = StateGraph(SupervisorState)
    retry = RetryPolicy(max_attempts=2)

    workflow.add_node("supervisor", supervisor_node)
    workflow.add_node("db_agent", db_node, retry_policy=retry)
    workflow.add_node("rag_agent", rag_node, retry_policy=retry)
    workflow.add_node("operation_agent", operation_node, retry_policy=retry)

    workflow.add_edge(START, "supervisor")

    workflow.add_conditional_edges(
        "supervisor",
        route_next,
        {
            "db_agent": "db_agent",
            "rag_agent": "rag_agent",
            "operation_agent": "operation_agent",
            END: END,
        },
    )

    workflow.add_edge("db_agent", "supervisor")
    workflow.add_edge("rag_agent", "supervisor")
    workflow.add_edge("operation_agent", "supervisor")

    return workflow.compile(checkpointer=InMemorySaver())


graph = build_graph()


def get_config(thread_id: str) -> RunnableConfig:
    return {
        "configurable": {"thread_id": thread_id},
        "recursion_limit": 15,
    }


def get_interrupt(result: dict) -> dict | None:
    interrupts = result.get("__interrupt__")
    return interrupts[0].value if interrupts else None


def get_answer(result: dict) -> str:
    return result["messages"][-1].text


async def run_turn(query: str, thread_id: str) -> dict:
    return await graph.ainvoke(
        {
            "messages": [{"role": "user", "content": query}],
            "next": "",
            "instruction": "",
            "tasks": [],
            "results": [],
        },
        config=get_config(thread_id),
    )


async def resume_turn(thread_id: str, decisions: list[dict]) -> dict:
    return await graph.ainvoke(
        Command(resume={"decisions": decisions}),
        config=get_config(thread_id),
    )


def ask_for_approval(action_requests: list[dict]) -> list[dict]:
    decisions = []

    for action in action_requests:
        print("\nApproval required:")
        print("Tool:", action["name"])
        print("Arguments:", action["args"])

        choice = input("Approve? (yes/no): ").strip().lower()
        if choice == "yes":
            decisions.append({"type": "approve"})
        else:
            decisions.append(
                {
                    "type": "reject",
                    "message": "Action rejected. Do not retry.",
                }
            )

    return decisions


async def main():
    thread_id = str(uuid4())
    print("Minion Supervisor Agent ready.")

    while True:
        try:
            query = input("\nYou: ").strip()
        except EOFError:
            break

        if query.lower() in ["exit", "quit"]:
            break

        if not query:
            continue

        try:
            result = await run_turn(query, thread_id)

            while (approval := get_interrupt(result)) is not None:
                decisions = ask_for_approval(approval["action_requests"])
                result = await resume_turn(thread_id, decisions)

            print("\nMinion:", get_answer(result))
        except Exception as exc:
            print("\nMinion: Request failed:", exc)


if __name__ == "__main__":
    asyncio.run(main())
