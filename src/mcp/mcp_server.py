import os
from typing import Literal

import psycopg
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from minion.agents.operation_agent.database import insert_ticket

load_dotenv()

mcp = FastMCP("Nexora Operations")


@mcp.tool()
def create_support_ticket(
    customer_id: str,
    subject: str,
    description: str,
    priority: Literal["low", "medium", "high"] = "medium",
) -> dict:
    """Create a support ticket for a customer."""

    role = os.getenv("USER_ROLE")

    if role not in ["admin", "support_staff"]:
        return {"success": False, "error": "Permission denied"}

    if not all([customer_id.strip(), subject.strip(), description.strip()]):
        return {"success": False, "error": "Required fields are missing"}

    try:
        return insert_ticket(customer_id, subject, description, priority)

    except (psycopg.Error, ValueError):
        return {
            "success": False,
            "error": "Database operation failed or outcome is uncertain",
        }


if __name__ == "__main__":
    mcp.run(transport="stdio")
