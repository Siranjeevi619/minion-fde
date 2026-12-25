import os

from dotenv import load_dotenv

load_dotenv()

embedding_model_name = os.environ["EMBEDDING_MODEL_NAME"]
database_url = os.environ["DATABASE_URL"]
