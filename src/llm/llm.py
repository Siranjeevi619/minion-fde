import os

from dotenv import load_dotenv
from langchain_openrouter import ChatOpenRouter

load_dotenv()

model_name = os.getenv("GROQ_MODEL_NAME")
model_api_key = os.getenv("GROQ_MODEL_API")
open_router_model_name = os.getenv("OPENROUTER_MODEL_NAME")
open_router_api_key = os.getenv("OPENROUTER_API_KEY")


if not model_api_key or not model_name:
    raise ValueError("GROQ_MODEL_API / GROQ_MODEL_NAME not found in .env")


model = ChatOpenRouter(
    model=open_router_model_name, api_key=open_router_api_key, temperature=0.5
)
