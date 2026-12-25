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


database = SQLDatabase(engine=db.engine)
toolkit = SQLDatabaseToolkit(db=database, llm=llm.model)

db_agent = create_sql_agent(
    llm=llm.model,
    toolkit=toolkit,
    agent_type="tool-calling",
    max_iterations=15,
)
