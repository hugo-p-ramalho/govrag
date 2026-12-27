"""Cliente HTTP reutilizável com a biblioteca padrão."""
import argparse
import json
import os
from urllib.request import Request, urlopen


def consultar(base, pergunta, chave=None, timeout=65, *, incluir_versao=False):
    """Inclui a versão do acervo quando solicitada, preservando o retorno padrão."""
    headers = {"Content-Type": "application/json"}
    request = Request(base.rstrip("/") + "/v1/consultas", headers=headers,
                      data=json.dumps({"pergunta": pergunta}).encode("utf-8"))
    if chave:
        request.add_unredirected_header("X-API-Key", chave)
    with urlopen(request, timeout=timeout) as response:
        result = json.load(response)
        if incluir_versao:
            result["versao_acervo"] = response.headers.get("X-GovRAG-Corpus-Version")
        return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("pergunta")
    cli.add_argument("--url", default="http://127.0.0.1:8000")
    args = cli.parse_args()
    print(json.dumps(consultar(args.url, args.pergunta, os.getenv("GOVRAG_API_KEY")),
                     ensure_ascii=False, indent=2))
