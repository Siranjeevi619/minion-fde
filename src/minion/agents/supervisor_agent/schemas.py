import json
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

AgentName = Literal[
    "rag_agent",
    "db_agent",
    "operation_agent",
]


class AgentTask(BaseModel):
    agent: AgentName
    instruction: str = Field(min_length=1)


class RouteDecision(BaseModel):
    mode: Literal["delegate", "direct", "clarify"]

    tasks: list[AgentTask] = Field(
        default_factory=list,
        max_length=3,
    )

    response: str = ""

    @field_validator("tasks", mode="before")
    @classmethod
    def parse_tasks(cls, value):
        if value is None:
            return []

        if isinstance(value, str):
            value = value.strip()
            if not value:
                return []
            try:
                value = json.loads(value)
            except json.JSONDecodeError:
                return []

        return value

    @model_validator(mode="after")
    def validate_plan(self):
        agents = [task.agent for task in self.tasks]

        if len(agents) != len(set(agents)):
            raise ValueError("Duplicate agents are not allowed")

        if self.mode == "delegate" and not self.tasks:
            raise ValueError("At least one task is required")

        if self.mode != "delegate":
            if self.tasks or not self.response.strip():
                raise ValueError("Invalid direct response")

        if "operation_agent" in agents:
            if agents[-1] != "operation_agent":
                raise ValueError("Operations must execute last")

        return self
