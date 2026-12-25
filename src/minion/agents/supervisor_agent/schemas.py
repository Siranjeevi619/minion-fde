from typing import Literal

from pydantic import BaseModel, Field

AgentName = Literal["rag_agent", "db_agent", "operation_agent"]
NextStep = Literal["rag_agent", "db_agent", "operation_agent", "finish"]


class RouteDecision(BaseModel):
    next: NextStep = Field(
        description="Next agent to call, or 'finish' to answer the user directly."
    )
    content: str = Field(
        min_length=1,
        description=(
            "Clear instruction for the chosen agent, or the final response to "
            "the user when next is 'finish'."
        ),
    )
