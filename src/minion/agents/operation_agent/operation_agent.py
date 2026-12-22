import asyncio
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from llm import llm
from minion.agents.operation_agent import prompt

MCP_SERVER_PATH = Path(__file__).resolve().parents[3] / "mcp" / "mcp_server.py"


async def main():

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    load_dotenv()

    if os.getenv("USER_ROLE") not in ["admin", "support_staff"]:
        print("Access denied.")
        return

    client = MultiServerMCPClient(
        {
            "operations": {
                "command": sys.executable,
                "args": [str(MCP_SERVER_PATH)],
                "transport": "stdio",
            }
        }
    )

    tools = await client.get_tools()

    agent = create_agent(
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

    config = {"configurable": {"thread_id": "operations-1"}, "recursion_limit": 25}

    while True:
        query = input("\nYou: ").strip()

        if query.lower() in ["exit", "quit"]:
            print("Goodbye!")
            break

        if not query:
            continue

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

        print("Agent:", result.value["messages"][-1].content)


if __name__ == "__main__":
    asyncio.run(main())
