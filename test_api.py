from hashlib import sha256
import os
import json
from tempfile import TemporaryDirectory
from urllib.request import HTTPRedirectHandler
from pathlib import Path
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from api import create_app
from cliente import consultar

ROOT = Path(__file__).resolve().parent


class ApiTest(unittest.TestCase):
    def test_alternate_corpus_and_authentication(self):
        app = create_app(ROOT / "acervo-exemplo.jsonl", limiar=0, chave="teste")
        with TestClient(app) as client:
            endpoint = "/v1/consultas"
            question = {"pergunta": "código de rastreio"}
            for key in ("", "incorreta"):
                response = client.post(endpoint, headers={"X-API-Key": key}, json=question)
                self.assertEqual(response.status_code, 401)
            headers = {"X-API-Key": "teste"}
            response = client.post(endpoint, headers=headers, json=question)
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()["fonte"]["id"], "entregas")
            self.assertEqual(response.headers["X-GovRAG-Corpus-Version"],
                             sha256((ROOT / "acervo-exemplo.jsonl").read_bytes()).hexdigest())
            outside = client.post(endpoint, headers=headers, json={"pergunta": "fotossíntese"})
            self.assertEqual(outside.json(), {"status": "evidencia_insuficiente"})
            self.assertEqual(client.post(endpoint, headers=headers,
                                         json={"pergunta": " "}).status_code, 422)

    def test_client_exposes_corpus_version_on_request(self):
        with patch("cliente.urlopen") as opener:
            http = opener.return_value.__enter__.return_value
            http.read.return_value = b'{"status":"evidencia_insuficiente"}'
            http.headers = {"X-GovRAG-Corpus-Version": "abc"}
            self.assertNotIn("versao_acervo", consultar("http://127.0.0.1", "Pergunta"))
            result = consultar("http://127.0.0.1", "Pergunta", incluir_versao=True)
            self.assertEqual(result["versao_acervo"], "abc")

    def test_invalid_jsonl_identifies_line(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "acervo.jsonl"
            path.write_text("\n[1,2]\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "linha 2"):
                create_app(path, limiar=0)

    def test_acervo_unicode_separators(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "acervo.jsonl"
            doc = dict(id="manual", title="Manual", source="local",
                       text="Prazo de rastreamento.\u2028Código de rastreio disponível.")
            path.write_text(json.dumps(doc, ensure_ascii=False) + "\n", encoding="utf-8")
            with TestClient(create_app(path, limiar=0)) as client:
                response = client.post("/v1/consultas", json={"pergunta": "código de rastreio"})
                self.assertEqual(response.json()["fonte"]["id"], "manual")

    def test_acervo_rejects_unpaired_unicode_escape_before_startup(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "acervo.jsonl"
            doc = dict(id="manual", title="Manual\ud800", source="local",
                       text="Código de rastreio disponível.")
            path.write_text("\n" + json.dumps(doc) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Unicode inválido no campo title da linha 2"):
                create_app(path, limiar=0)

    def test_invalid_generator_citation_is_http_error(self):
        with patch("api.Ollama", return_value=lambda *_: '{"trecho":99,"citacao":"inválido"}'):
            with TestClient(create_app(ROOT / "acervo-exemplo.jsonl", limiar=0,
                                       modelo="teste")) as client:
                self.assertEqual(client.post("/v1/consultas",
                                             json={"pergunta": "código de rastreio"}).status_code, 502)

    def test_api_key_is_not_copied_to_redirect(self):
        with patch("cliente.urlopen") as opener:
            opener.return_value.__enter__.return_value.read.return_value = b"{}"
            consultar("http://127.0.0.1", "Pergunta", "test-key")
            request = opener.call_args.args[0]
            self.assertEqual(request.get_header("X-api-key"), "test-key")
            redirected = HTTPRedirectHandler().redirect_request(
                request, None, 302, "Found", {}, "https://example.com"
            )
            self.assertIsNone(redirected.get_header("X-api-key"))

    def test_required_key(self):
        with patch.dict(os.environ, {"GOVRAG_REQUIRE_KEY": "1"}):
            with self.assertRaises(ValueError):
                create_app(chave="")
