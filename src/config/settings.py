import os

from dotenv import load_dotenv

load_dotenv()

embedding_model_name = os.environ["EMBEDDING_MODEL_NAME"]
database_url = os.environ["DATABASE_URL"]

openrouter_api_key = os.getenv("OPENROUTER_API_KEY")

