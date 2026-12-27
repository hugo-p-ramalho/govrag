"""API local de consulta a um acervo configurado pelo operador."""
from hashlib import sha256
from hmac import compare_digest
import io
import json
import math
import os
from pathlib import Path
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, HTTPException, Security
from fastapi import Response as HTTPResponse
from fastapi.security import APIKeyHeader
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, StringConstraints

from govrag import Search
from respostas import Ollama, answer

ROOT = Path(__file__).resolve().parent
KEY_HEADER = APIKeyHeader(name="X-API-Key", auto_error=False)


class Question(BaseModel):
    pergunta: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1,
                                               max_length=1000)]


class Source(BaseModel):
    id: str
    title: str
    source: str
    passage: str


class Response(BaseModel):
    status: Literal["citacao", "evidencia_insuficiente"]
    citacao: str | None = None
    fonte: Source | None = None


def create_app(acervo=None, limiar=None, chave=None, modelo=None):
    path = Path(acervo or os.getenv("GOVRAG_ACERVO", ROOT / "lgpd.jsonl"))
    if limiar is None:
        limiar = float(os.getenv("GOVRAG_LIMIAR", "6.176129092973108"))
    if not math.isfinite(limiar) or limiar < 0:
        raise ValueError("GOVRAG_LIMIAR deve ser finito e não negativo")
    secret = (os.getenv("GOVRAG_API_KEY", "") if chave is None else chave).encode()
    if os.getenv("GOVRAG_REQUIRE_KEY") == "1" and not secret:
        raise ValueError("Defina GOVRAG_API_KEY antes de iniciar")
    selected = modelo or os.getenv("GOVRAG_OLLAMA_MODEL")
    generator = Ollama(selected) if selected else None
    raw = path.read_bytes()
    version = sha256(raw).hexdigest()
    index = Search(json.loads(line) for line in io.StringIO(raw.decode('utf-8-sig')) if line.strip())
    app = FastAPI(title="GovRAG", version="1.0.0")

    def authorize(key: str | None = Security(KEY_HEADER)):
        if secret and not compare_digest((key or "").encode(), secret):
            raise HTTPException(401, "Chave da API ausente ou inválida")

    @app.get("/health")
    def health():
        return {"status": "ok", "modo": "ollama" if generator else "extrativo"}

    @app.post("/v1/consultas", response_model=Response, response_model_exclude_none=True,
              dependencies=[Depends(authorize)], responses={200: {"headers": {
                  "X-GovRAG-Corpus-Version": {"schema": {"type": "string"},
                                              "description": "SHA-256 do acervo carregado"}
              }}})
    def query(body: Question, response: HTTPResponse):
        response.headers["X-GovRAG-Corpus-Version"] = version
        result = answer(index, body.pergunta, min_score=limiar, generator=generator)
        if result["status"] == "falha_gerador":
            raise HTTPException(503, "Gerador local indisponível")
        if result["status"] == "citacao_invalida":
            raise HTTPException(502, "O gerador retornou citação inválida")
        return result

    app.mount("/painel", StaticFiles(directory=ROOT / "web", html=True), name="painel")
    return app
