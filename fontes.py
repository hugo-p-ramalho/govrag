"""Adaptador da edição consolidada disponibilizada pela Câmara."""
import argparse
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re

URL = ("https://www2.camara.leg.br/legin/fed/lei/2018/"
       "lei-13709-14-agosto-2018-787077-normaatualizada-pl.html")
ARTICLE = re.compile(r"^Art\.\s*(\d+(?:-[A-Z]+)?)(?:[º°.]|\s|$)", re.I)


class Paragraphs(HTMLParser):
    def __init__(self):
        super().__init__()
        self.current = None
        self.rows = []

    def handle_starttag(self, tag, attrs):
        if tag == "p":
            self.current = []

    def handle_data(self, text):
        if self.current is not None:
            self.current.append(text)

    def handle_endtag(self, tag):
        if tag == "p" and self.current is not None:
            text = " ".join("".join(self.current).split())
            if text:
                self.rows.append(text)
            self.current = None


def convert(raw):
    parser = Paragraphs()
    parser.feed(raw.decode("utf-8-sig"))
    articles = {}
    article = None
    for paragraph in parser.rows:
        if paragraph.startswith("Brasília,"):
            break
        if paragraph.startswith(("CAPÍTULO ", "Seção ")):
            article = None
        if match := ARTICLE.match(paragraph):
            article = match[1].upper()
            if article in articles:
                raise ValueError(f"Artigo duplicado: {article}")
            articles[article] = []
        if article:
            articles[article].append(paragraph)
    if not {"1", "5", "18", "52", "65"} <= articles.keys():
        raise ValueError("Não foi possível identificar os artigos esperados")
    snapshot = hashlib.sha256(raw).hexdigest()
    return [dict(id=f"lgpd-art-{article}", title=f"LGPD, art. {article}", source=URL,
                 text="\n".join(rows), snapshot_sha256=snapshot)
            for article, rows in articles.items()]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("html", type=Path)
    parser.add_argument("saida", type=Path)
    args = parser.parse_args()
    docs = convert(args.html.read_bytes())
    args.saida.write_text("".join(json.dumps(doc, ensure_ascii=False) + "\n" for doc in docs),
                          encoding="utf-8")
    print(f"{len(docs)} artigos")
