from dotenv import load_dotenv, find_dotenv
import os

# Robustly find and load .env from the current working directory or parents
dotenv_path = find_dotenv(filename=".env", usecwd=True)
load_dotenv(dotenv_path, override=True)

POSTGRES_DSN = os.getenv("POSTGRES_DSN", "postgresql+psycopg://app:app@localhost:5432/jobs")
NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASS = os.getenv("NEO4J_PASS", "password")

ADZUNA_APP_ID = os.getenv("ADZUNA_APP_ID")
ADZUNA_APP_KEY = os.getenv("ADZUNA_APP_KEY")
