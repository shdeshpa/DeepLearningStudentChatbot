import os
from dotenv import load_dotenv

load_dotenv()

DB_PASSWORD = os.getenv("DB_PASSWORD")
if DB_PASSWORD is None:
    raise ValueError("DB_PASSWORD is not set in the environment variables, please export DB_PASSWORD=<password>")

INDEX_PATH = "/tmp/faiss_index"