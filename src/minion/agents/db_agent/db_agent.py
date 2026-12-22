from langchain_classic.agents import create_sql_agent
from langchain_community.agent_toolkits import SQLDatabaseToolkit
from langchain_community.utilities import SQLDatabase

from config import db
from llm import llm

db = SQLDatabase(engine=db.engine)


toolkit = SQLDatabaseToolkit(db=db, llm=llm.model)


agent = create_sql_agent(
    llm=llm.model,
    toolkit=toolkit,
    agent_type="tool-calling",
    verbose=True,
    max_iterations=15,
)


while True:
    question = input("\nyou : ")

    if question.lower().strip() == "exit":
        break

    try:
        response = agent.invoke({"input": question})
        print("\n Bot: ", response["output"])
    except Exception as ex:
        print("Error :", ex)
