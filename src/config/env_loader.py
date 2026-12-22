import os

from dotenv import load_dotenv

load_dotenv()

model_name = os.getenv("GROQ_MODEL_NAME")
model_api_key = os.getenv("GROQ_MODEL_API")


if model_api_key or model_name:
    raise ValueError("ENV not found")
