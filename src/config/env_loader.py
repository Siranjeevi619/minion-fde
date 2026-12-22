import os

from dotenv import load_dotenv

load_dotenv()

model_name = os.getenv("GROQ_MODEL_NAME")
model_api_key = os.getenv("GROQ_MODEL_API")
embedding_model_name = os.getenv("EMBEDDING_MODEL_NAME")
database_url = os.getenv("DATABASE_URL")
user_role = os.getenv("USER_ROLE")


if not model_api_key or not model_name:
    raise ValueError("ENV not found")
