from pydantic import BaseModel


class User(BaseModel):
    username: str
    email: str
    password: str
    role: str

class Convo(BaseModel):
    query: str
    response: str

class Chat(BaseModel):
    conversation: list[Convo]
