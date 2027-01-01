import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread
import unittest
from urllib.error import HTTPError

from govrag import Search, read_jsonl
from respostas import LlamaCpp, Ollama, answer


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
                             {"status": "citacao_invalida"})
        self.assertEqual(answer(self.index, "prazo", 0, lambda *_: "{}"),
                         {"status": "evidencia_insuficiente"})

    def test_evaluator_separates_invalid_quote_from_abstention(self):
        from avaliar_respostas import evaluate
        corpus = Search(read_jsonl("lgpd.jsonl"))
        question = {"pergunta": "Quem deve indicar o encarregado pelo tratamento?", "id": None}
        fixture = json.dumps({"trecho": 4, "citacao": self.quote})
        result = evaluate(corpus, [question], lambda *_: fixture)
        self.assertEqual(result["totais"], {"citacao_invalida": 1})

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

    def test_scoped_references_are_not_used_for_other_sources(self):
        from referencias_lgpd import reference_for
        from govrag import tokens
        question = "Qual o percentual máximo da multa simples sobre o faturamento da empresa?"
        source = Search([dict(id="lgpd-art-52", title="Manual", source="local",
                              text="Art. 52. Texto de exemplo.\nII - multa simples, de até 2%")])
        self.assertEqual(reference_for(source, set(tokens(question))), [])
        corpus = Search(read_jsonl("lgpd.jsonl"))
        result = answer(corpus, question)
        self.assertEqual(result["fonte"]["id"], "lgpd-art-52")
        self.assertIn("multa simples, de até 2%", result["citacao"])

    def test_threshold(self):
        self.assertEqual(answer(self.index, "prazo", 100), {"status": "evidencia_insuficiente"})

    def test_local_generators_do_not_follow_redirects(self):
        received = []

        class RedirectServer(BaseHTTPRequestHandler):
            def do_POST(self):
                received.append(self.path)
                self.send_response(302)
                self.send_header("Location", "/redirected")
                self.end_headers()

            def do_GET(self):
                received.append(self.path)
                self.send_error(404)

            def log_message(self, *args):
                pass

        with HTTPServer(("127.0.0.1", 0), RedirectServer) as server:
            worker = Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                for generator in (Ollama, LlamaCpp):
                    with self.assertRaises(HTTPError) as error:
                        generator("test-model", server.server_port)("consulta sintética")
                    self.assertEqual(error.exception.code, 302)
            finally:
                server.shutdown()
                worker.join()
        self.assertEqual(received, ["/api/generate", "/v1/chat/completions"])
