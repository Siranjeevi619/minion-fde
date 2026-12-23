import asyncio
import os
import shutil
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

WEB_SEARCH_TOOLS = {
    "search_text",
    "search_images",
    "search_news",
    "search_videos",
    "search_books",
    "extract_content",
}
MAX_WEB_SEARCH_RESULTS = 3
MAX_WEB_OUTPUT_CHARS = 2500


def get_ddgs_command() -> str:
    executable = Path(sys.executable).with_name(
        "ddgs.exe" if os.name == "nt" else "ddgs"
    )

    if executable.exists():
        return str(executable)

    return shutil.which("ddgs") or "ddgs"


async def limit_web_search_output(request: MCPToolCallRequest, handler):
    if request.server_name != "web_search":
        return await handler(request)

    if request.name in WEB_SEARCH_TOOLS:
        args = dict(request.args)
        try:
            requested = int(args.get("max_results", MAX_WEB_SEARCH_RESULTS))
        except (TypeError, ValueError):
            requested = MAX_WEB_SEARCH_RESULTS

        args["max_results"] = max(1, min(requested, MAX_WEB_SEARCH_RESULTS))
        request = request.override(args=args)

    result = await handler(request)

    if isinstance(result, CallToolResult):
        text = "\n\n".join(
            block.text
            for block in result.content
            if getattr(block, "type", None) == "text"
        )

        if len(text) > MAX_WEB_OUTPUT_CHARS:
            text = (
                text[:MAX_WEB_OUTPUT_CHARS]
                + "\n\n[Output truncated to fit model context.]"
            )

        return CallToolResult(
            content=[TextContent(type="text", text=text)],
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
                "command": get_ddgs_command(),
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


async def run_operation_turn(agent, config: dict, query: str) -> str:
    result = await agent.ainvoke(
        {"messages": [{"role": "user", "content": query}]},
        config=config,
        version="v2",
    )

    while result.interrupts:
        decisions = []

        for action in result.interrupts[0].value["action_requests"]:
            print("\nApproval required:")
            print("Tool:", action["name"])
            print("Arguments:", action["args"])

            while True:
                choice = input("Approve? (yes/no): ").lower().strip()

                if choice == "yes":
                    decisions.append({"type": "approve"})
                    break

                if choice == "no":
                    decisions.append(
                        {
                            "type": "reject",
                            "message": "Action rejected. Do not retry.",
                        }
                    )
                    break

                print("Please enter yes or no.")

        result = await agent.ainvoke(
            Command(resume={"decisions": decisions}), config=config, version="v2"
        )

    return result.value["messages"][-1].content


async def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    load_dotenv()

    client = create_operation_client()
    tools = await client.get_tools()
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
