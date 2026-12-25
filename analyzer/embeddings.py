import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

def create_embeddings(texts,task_type):
    with genai.Client(
        api_key=os.getenv("GEMINI_API_KEY"),
        http_options={"timeout": 20000},

    ) as client:
        response = client.models.embed_content(
            model=os.environ["GEMINI_EMBEDDING_MODEL"],
            contents=texts,
            config={"task_type": task_type},
        )

    return [embedding.values for embedding in response.embeddings]