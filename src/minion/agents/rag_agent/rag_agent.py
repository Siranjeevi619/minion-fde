from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_chroma import Chroma
from langchain_core.tools import tool

from llm import llm
from minion.agents.rag_agent.persist_db import (
    CHROMA_DIR,
    COLLECTION_NAME,
    get_embedding_model,
)
from minion.agents.rag_agent.prompt import SYSTEM_PROMPT

load_dotenv()


@lru_cache(maxsize=1)
def create_rag_agent():
    embedding_model = get_embedding_model()

    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        persist_directory=CHROMA_DIR,
        embedding_function=embedding_model,
    )

    retriever = vector_store.as_retriever(search_kwargs={"k": 3})

    @tool
    def search_company_policies(query: str):
        """Search company policy documents for information about
        leave, attendance, employment, HR and other company policies."""

        documents = retriever.invoke(query)

        return "\n\n".join(
            f"Source: {Path(doc.metadata['source']).name}\n"
            f"Page: {doc.metadata['page'] + 1}\n"
            f"Content: {doc.page_content}"
            for doc in documents
        )

    return create_agent(
        model=llm.model,
        system_prompt=SYSTEM_PROMPT,
        tools=[search_company_policies],
    )


def main():
    agent = create_rag_agent()

    while True:
        question = input("\nYou: ")

        if question.lower() in ["exit", "quit"]:
            break

        response = agent.invoke({"messages": [{"role": "user", "content": question}]})

        print("\nAgent:", response["messages"][-1].content)


if __name__ == "__main__":
    main()
