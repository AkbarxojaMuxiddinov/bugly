from unittest.mock import patch

from django.test import SimpleTestCase

from analyzer.retrieval import search_documents


class RetrievalTests(SimpleTestCase):
    def test_returns_the_most_relevant_document(self):
        documents = [
            {"title": "KeyError", "text": "Missing dictionary key"},
            {"title": "TypeError", "text": "Wrong value type"},
        ]
        data = {"documents": documents, "vectors": [[1, 0], [0, 1]]}

        with patch("analyzer.retrieval.load_documents", return_value=documents), patch(
            "analyzer.retrieval.load_embeddings", return_value=data
        ), patch("analyzer.retrieval.create_embeddings", return_value=[[1, 0]]) as embed:
            result = search_documents("Missing key")

        self.assertEqual(result, [documents[0]])
        embed.assert_called_once_with(["Missing key"], task_type="RETRIEVAL_QUERY")

    def test_returns_no_source_for_unrelated_question(self):
        documents = [{"title": "KeyError", "text": "Missing dictionary key"}]
        data = {"documents": documents, "vectors": [[1, 0]]}

        with patch("analyzer.retrieval.load_documents", return_value=documents), patch(
            "analyzer.retrieval.load_embeddings", return_value=data
        ), patch("analyzer.retrieval.create_embeddings", return_value=[[0, 1]]):
            self.assertEqual(search_documents("Unrelated question"), [])
