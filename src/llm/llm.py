import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

model_name = os.getenv("GROQ_MODEL_NAME")
model_api_key = os.getenv("GROQ_MODEL_API")


if not model_api_key or not model_name:
    raise ValueError("GROQ_MODEL_API / GROQ_MODEL_NAME not found in .env")


model = ChatGroq(model=model_name, api_key=model_api_key, temperature=0.5)
