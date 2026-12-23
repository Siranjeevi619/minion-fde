from typing import TypedDict

from langgraph.graph import MessagesState

from minion.agents.supervisor_agent.schemas import AgentName


class Task(TypedDict):
    agent: AgentName
    instruction: str


class AgentResult(TypedDict):
    agent: AgentName
    output: str


class SupervisorState(MessagesState):
    tasks: list[Task]
    results: list[AgentResult]
    current_step: int
    mode: str
    response: str
    error: str
