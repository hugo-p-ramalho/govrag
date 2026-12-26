import unittest

from govrag import Search, read_jsonl
from avaliar import evaluate


class SearchTest(unittest.TestCase):
    def test_custom_source(self):
        doc = dict(id="manual", title="Manual", source="manual.txt",
                   text="Recorrência de pedidos\nRecorrência por cliente")
        index = Search([doc])
        hits = index.search("recorrencia", 5)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]["source"], "manual.txt")
        self.assertEqual(index.search("fotossintese"), [])
        self.assertEqual(index.search("recorrencia", min_score=100), [])
        with self.assertRaises(ValueError):
            Search([doc, doc])

    def test_benchmark(self):
        result = evaluate(Search(read_jsonl("lgpd.jsonl")), read_jsonl("perguntas.jsonl"))
        self.assertEqual(result["respondiveis"], 8)
        self.assertEqual(result["hit_at_k"], 1)
