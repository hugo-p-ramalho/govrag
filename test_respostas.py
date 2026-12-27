import json
import unittest

from govrag import Search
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

    def test_threshold(self):
        self.assertEqual(answer(self.index, "prazo", 100), {"status": "evidencia_insuficiente"})
