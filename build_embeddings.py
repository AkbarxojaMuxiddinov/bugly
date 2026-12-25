import json

from analyzer.embeddings import create_embeddings
from analyzer.retrieval import load_documents, prepare_document_texts


def main():
    documents = load_documents()

    if not documents:
        print("Manbalar topilmadi.")
        return

    texts = prepare_document_texts(documents)

    vectors = create_embeddings(
        texts,
        task_type="RETRIEVAL_DOCUMENT",

    )

    if len(vectors) != len(documents):
        raise ValueError("Manbalar va vektorlar soni mos kelmadi.")

    output = {
        "documents": documents,
        "vectors": vectors,
    }

    from pathlib import Path

    output_file = (
            Path(__file__).resolve().parent
            / "knowledge"
            / "embeddings.json"
    )

    output_file.write_text(
        json.dumps(output, ensure_ascii=False),
        encoding="utf-8",
    )

    print(f"{len(documents)} ta manbaning embedding’i saqlandi.")


if __name__ == "__main__":
    main()