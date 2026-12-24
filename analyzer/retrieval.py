import json
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity






KNOWLEDGE_FILE = (
    Path(__file__).resolve().parent.parent
    / "knowledge"
    / "python_errors.json"
)


def load_documents():
    with KNOWLEDGE_FILE.open(encoding="utf-8") as file:
        return json.load(file)



def search_documents(query):
    documents = load_documents()

    if not documents:
        return []

    texts = [
        document["title"] + " " + document["text"]
        for document in documents
    ]

    vectorizer = TfidfVectorizer()
    document_vectors = vectorizer.fit_transform(texts)
    query_vector = vectorizer.transform([query])

    scores = cosine_similarity(query_vector, document_vectors)[0]
    best_index = scores.argmax()

    if scores[best_index] <= 0:
        return []

    return [documents[best_index]]