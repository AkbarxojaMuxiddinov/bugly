import json
from pathlib import Path
from google.genai.errors import APIError

try:
    from httpx2 import TransportError
except ImportError:
    from httpx import TransportError

from .embeddings import create_embeddings
from sklearn.metrics.pairwise import cosine_similarity






KNOWLEDGE_FILE = (
    Path(__file__).resolve().parent.parent
    / "knowledge"
    / "python_errors.json"
)


EMBEDDINGS_FILE = (
    Path(__file__).resolve().parent.parent
    / "knowledge"
    / "embeddings.json"
)


def load_documents():
    with KNOWLEDGE_FILE.open(encoding="utf-8") as file:
        return json.load(file)


def load_embeddings():
    with EMBEDDINGS_FILE.open(encoding="utf-8") as file:
        return json.load(file)



def prepare_document_texts(documents):
    return [
        document["title"] + "\n" + document["text"]
        for document in documents
    ]




def search_documents(query):
    if not query.strip():
        return []

    try:
        data = load_embeddings()
        documents = data["documents"]
        document_vectors = data["vectors"]

        if not documents or len(documents) != len(document_vectors):
            return []

        if documents != load_documents():
            return []

        query_vectors = create_embeddings(
            [query],
            task_type="RETRIEVAL_QUERY",
        )

        scores = cosine_similarity(query_vectors, document_vectors)[0]
        best_index = int(scores.argmax())

        if float(scores[best_index]) < 0.58:
            return []

        return [documents[best_index]]
    except (OSError, ValueError, KeyError, TypeError, APIError, TransportError):
        return []
