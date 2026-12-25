from langgraph.graph import MessagesState


class SupervisorState(MessagesState):
    next: str
    instruction: str
    tasks: list[dict[str, str]]
    results: list[dict[str, str]]
