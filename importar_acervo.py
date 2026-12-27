"""Converte documentos locais em um acervo JSONL pesquisável."""
import argparse
import json
import re
from pathlib import Path

from govrag import Search


def import_documents(paths):
    documents = []
    for path in paths:
        if path.suffix.lower() not in {".md", ".txt"}:
            raise ValueError(f"Formato não aceito: {path.name}")
        text = path.read_text(encoding="utf-8-sig")
        if path.suffix.lower() == ".txt":
            text = "\n".join(" ".join(block.split())
                             for block in re.split(r"\n[ \t]*\n", text) if block.strip())
        documents.append(dict(id=path.stem, title=path.stem, source=path.name, text=text))
    return documents, Search(documents)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("arquivos", nargs="+", type=Path)
    cli.add_argument("--saida", type=Path)
    args = cli.parse_args()
    documents, index = import_documents(args.arquivos)
    if args.saida:
        with args.saida.open("x", encoding="utf-8") as out:
            for doc in documents:
                out.write(json.dumps(doc, ensure_ascii=False) + "\n")
    else:
        for hit, _, _ in index.passages[:5]:
            print(json.dumps(hit, ensure_ascii=False))
    print(f"{len(documents)} documentos, {len(index.passages)} trechos")
