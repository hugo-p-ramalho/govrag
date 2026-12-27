from hashlib import sha256
import os
from pathlib import Path
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from api import create_app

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

    def test_required_key(self):
        with patch.dict(os.environ, {"GOVRAG_REQUIRE_KEY": "1"}):
            with self.assertRaises(ValueError):
                create_app(chave="")
