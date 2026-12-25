from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from llm import llm
from minion.agents.supervisor_agent.prompt import ROUTER_SYSTEM_PROMPT
from minion.agents.supervisor_agent.schemas import RouteDecision
from minion.agents.supervisor_agent.state import SupervisorState

MAX_HISTORY_MESSAGES = 12

router = llm.model.with_structured_output(RouteDecision).with_retry(
    stop_after_attempt=3
)


async def supervisor_node(state: SupervisorState) -> dict:
    messages = [
        SystemMessage(content=ROUTER_SYSTEM_PROMPT),
        *state["messages"][-MAX_HISTORY_MESSAGES:],
    ]

    results = state.get("results") or []
    if results:
        summary = "\n\n".join(
            f"[{item['agent']}]\n{item['output']}" for item in results
        )
        messages.append(
            HumanMessage(
                content=(
                    f"Agent results so far:\n\n{summary}\n\n"
                    "Choose the next agent if more work is needed, or choose "
                    "'finish' and write the final answer for the user."
                )
            )
        )

    decision = await router.ainvoke(messages)

    if decision.next == "finish":
        return {
            "next": "finish",
            "messages": [AIMessage(content=decision.content)],
        }

    return {
        "next": decision.next,
        "instruction": decision.content,
        "tasks": [
            *state.get("tasks", []),
            {"agent": decision.next, "instruction": decision.content},
        ],
    }
