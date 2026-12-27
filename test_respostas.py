import json
import unittest

from govrag import Search, read_jsonl
from respostas import answer


class AnswerTest(unittest.TestCase):
    def setUp(self):
        self.quote = "O prazo padrão é de cinco dias úteis."
        self.index = Search([dict(id="manual", title="Manual", source="local",
                                  text=self.quote)])

    def test_valid_literal_quote(self):
        result = answer(self.index, "prazo padrão", 0, lambda *_: json.dumps(
            dict(trecho=1, citacao=self.quote)))
        self.assertEqual(result["citacao"], self.quote)
        self.assertEqual(result["fonte"]["id"], "manual")

    def test_invalid_quotes(self):
        for cited in [dict(trecho=2, citacao=self.quote),
                      dict(trecho=1, citacao="Prazo padrão de quarenta dias úteis.")]:
            self.assertEqual(answer(self.index, "prazo", 0, lambda *_: json.dumps(cited)),
                             {"status": "evidencia_insuficiente"})

    def test_low_coverage_abstains(self):
        self.assertEqual(
            answer(self.index, "prazo passaporte renovação consulado documentos", 0),
            {"status": "evidencia_insuficiente"},
        )

    def test_context_regressions(self):
        index = Search(read_jsonl("lgpd.jsonl"))
        questions = read_jsonl("perguntas-contexto.jsonl")
        answer_with_context = answer(index, questions[2]["pergunta"])
        self.assertEqual(answer_with_context["fonte"]["id"], "lgpd-art-16")
        self.assertIn("autorizada a conservação", answer_with_context["citacao"])
        self.assertIn(questions[2]["evidencia"], answer_with_context["citacao"])
        self.assertEqual(answer(index, questions[-1]["pergunta"]),
                         {"status": "evidencia_insuficiente"})

    def test_threshold(self):
        self.assertEqual(answer(self.index, "prazo", 100), {"status": "evidencia_insuficiente"})
