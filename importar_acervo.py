"""Converte documentos locais em um acervo JSONL pesquisável."""
import argparse
import json
import re
from pathlib import Path

from govrag import Search


MARKDOWN_STRUCTURE = re.compile(r"^(?:#{1,6}(?:\s|$)|>|[-+*]\s|\d+[.)]\s|\||(?:=+|-+|\*{3,}|_{3,})\s*$)")
MARKDOWN_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")


def markdown_passages(text):
    passages, paragraph = [], []
    fence = None
    for line in text.split("\n"):
        stripped = line.strip()
        marker = MARKDOWN_FENCE.match(line)
        if fence:
            passages.append(line)
            if (marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence)
                    and not marker[2].strip()):
                fence = None
        elif marker or not stripped or MARKDOWN_STRUCTURE.match(stripped) or line.startswith(("    ", "\t")):
            if paragraph:
                passages.append(" ".join(paragraph))
                paragraph.clear()
            if marker:
                fence = marker[1]
            passages.append(line)
        else:
            paragraph.append(stripped)
    if paragraph:
        passages.append(" ".join(paragraph))
    return "\n".join(passages)


def import_documents(paths):
    documents = []
    for path in paths:
        if path.suffix.lower() not in {".md", ".txt"}:
            raise ValueError(f"Formato não aceito: {path.name}")
        text = path.read_text(encoding="utf-8-sig")
        if path.suffix.lower() == ".txt":
            text = "\n".join(" ".join(block.split())
                             for block in re.split(r"\n[ \t]*\n", text) if block.strip())
        else:
            text = markdown_passages(text)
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
