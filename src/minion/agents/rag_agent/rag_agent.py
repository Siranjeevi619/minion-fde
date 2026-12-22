from pathlib import Path

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_chroma import Chroma
from langchain_core.tools import tool

from llm import llm
from minion.agents.rag_agent.persist_db import get_embedding_model
from minion.agents.rag_agent.prompt import SYSTEM_PROMPT

load_dotenv()

llm = llm.model

embedding_model = get_embedding_model()

vector_store = Chroma(
    collection_name="company_policies",
    persist_directory="./chroma_db",
    embedding_function=embedding_model,
)

retriever = vector_store.as_retriever(search_kwargs={"k": 3})


@tool
def retriever_tool(query: str):
    """Search company policy documents for information about
    leave, attendance, employment, HR and other company policies."""

    document = retriever.invoke(query)

    return "\n\n".join(
        f"Source: {Path(doc.metadata['source']).name}\n"
        f"Page: {doc.metadata['page'] + 1}\n"
        f"Content: {doc.page_content}"
        for doc in document
    )


agent = create_agent(model=llm, system_prompt=SYSTEM_PROMPT, tools=[retriever_tool])


while True:
    question = input("\nYou: ")

    if question.lower() in ["exit", "quit"]:
        break

    response = agent.invoke({"messages": [{"role": "user", "content": question}]})

    print("\nAgent:", response["messages"][-1].content)
