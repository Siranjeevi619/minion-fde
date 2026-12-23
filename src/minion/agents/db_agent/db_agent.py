from langchain_community.agent_toolkits import SQLDatabaseToolkit
from langchain_community.agent_toolkits.sql.base import create_sql_agent
from langchain_community.utilities import SQLDatabase

from config import db
from llm import llm


def create_db_agent():
    database = SQLDatabase(engine=db.engine)
    toolkit = SQLDatabaseToolkit(db=database, llm=llm.model)

    return create_sql_agent(
        llm=llm.model,
        toolkit=toolkit,
        agent_type="tool-calling",
        max_iterations=15,
    )


def main():
    agent = create_db_agent()

    while True:
        question = input("\nyou : ")

        if question.lower().strip() == "exit":
            break

        try:
            response = agent.invoke({"input": question})
            print("\n Bot: ", response["output"])
        except Exception as ex:
            print("Error :", ex)


if __name__ == "__main__":
    main()
