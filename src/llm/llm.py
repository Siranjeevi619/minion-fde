import os

from dotenv import load_dotenv
from langchain_openrouter import ChatOpenRouter

load_dotenv()

model = ChatOpenRouter(
    model=os.environ["OPENROUTER_MODEL_NAME"],
    api_key=os.environ["OPENROUTER_API_KEY"],
    temperature=0.5,
)
