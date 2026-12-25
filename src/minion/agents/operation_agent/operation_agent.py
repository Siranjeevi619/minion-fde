import asyncio
import sys
from pathlib import Path

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.interceptors import MCPToolCallRequest
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command
from mcp.types import CallToolResult, TextContent

from llm import llm
from minion.agents.operation_agent import prompt

MCP_SERVER_PATH = Path(__file__).resolve().parents[3] / "mcp" / "mcp_server.py"

SEARCH_TOOLS = {
    "search_text",
    "search_images",
    "search_news",
    "search_videos",
    "search_books",
}
FETCH_TOOLS = {"extract_content"}
WEB_SEARCH_TOOLS = SEARCH_TOOLS | FETCH_TOOLS
MAX_WEB_SEARCH_RESULTS = 3
MAX_WEB_OUTPUT_CHARS = 2500


def ddgs_command() -> str:
    executable = "ddgs.exe" if sys.platform == "win32" else "ddgs"
    return str(Path(sys.executable).with_name(executable))


async def limit_web_search_output(request: MCPToolCallRequest, handler):
    """Keep web search results small enough for the model context."""
    if request.server_name != "web_search":
        return await handler(request)

    if request.name in SEARCH_TOOLS:
        request = request.override(
            args={**request.args, "max_results": MAX_WEB_SEARCH_RESULTS}
        )

    result = await handler(request)

    if not isinstance(result, CallToolResult):
        return result

    text = "\n\n".join(
        block.text
        for block in result.content
        if isinstance(block, TextContent)
    )

    if len(text) > MAX_WEB_OUTPUT_CHARS:
        return CallToolResult(
            content=[
                TextContent(
                    type="text",
                    text=text[:MAX_WEB_OUTPUT_CHARS]
                    + "\n\n[Output truncated to fit model context.]",
                )
            ],
            isError=result.isError,
        )

    return result


def create_operation_client() -> MultiServerMCPClient:
    return MultiServerMCPClient(
        {
            "operations": {
                "command": sys.executable,
                "args": [str(MCP_SERVER_PATH)],
                "transport": "stdio",
            },
            "web_search": {
                "command": ddgs_command(),
                "args": ["mcp"],
                "transport": "stdio",
            },
        },
        tool_interceptors=[limit_web_search_output],
    )


def create_operation_agent(tools):
    return create_agent(
        model=llm.model,
        tools=tools,
        system_prompt=prompt.SYSTEM_PROMPT,
        middleware=[
            HumanInTheLoopMiddleware(
                interrupt_on={
                    "create_support_ticket": {
                        "allowed_decisions": ["approve", "reject"]
                    }
                }
            )
        ],
        checkpointer=InMemorySaver(),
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


async def run_operation_turn(agent, config: dict, query: str) -> str:
    result = await agent.ainvoke(
        {"messages": [{"role": "user", "content": query}]},
        config=config,
        version="v2",
    )

    while result.interrupts:
        action_requests = result.interrupts[0].value["action_requests"]
        decisions = ask_for_approval(action_requests)
        result = await agent.ainvoke(
            Command(resume={"decisions": decisions}),
            config=config,
            version="v2",
        )

    return result.value["messages"][-1].text


async def main():
    load_dotenv()

    tools = await create_operation_client().get_tools()
    agent = create_operation_agent(tools)
    config = {"configurable": {"thread_id": "operations-1"}, "recursion_limit": 25}

    while True:
        try:
            query = input("\nYou: ").strip()
        except EOFError:
            break

        if query.lower() in ["exit", "quit"]:
            print("Goodbye!")
            break

        if not query:
            continue

        answer = await run_operation_turn(agent, config, query)
        print("Agent:", answer)


if __name__ == "__main__":
    asyncio.run(main())
