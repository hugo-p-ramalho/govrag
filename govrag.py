"""Busca lexical com citações, executável localmente ou importável."""
import argparse
from collections import Counter, defaultdict
import io
import json
import math
from pathlib import Path
import re
import unicodedata

STOP = set("a ao as com como da das de do dos e em na nas no nos o os ou para pela pelo por qual que se um uma".split())
DOCUMENT_FIELDS = ("id", "title", "source", "text")


def tokens(text):
    plain = "".join(c for c in unicodedata.normalize("NFKD", text.casefold())
                    if not unicodedata.combining(c))
    return [term for term in re.findall(r"[a-z0-9]+", plain) if term not in STOP]


class Search:
    def __init__(self, documents):
        ids = set()
        self.passages = []
        self.opening = {}
        for doc in documents:
            if any(not isinstance(doc.get(key), str) or not doc[key].strip()
                   for key in DOCUMENT_FIELDS) or doc["id"] in ids:
                raise ValueError("Documento inválido ou com identificador duplicado")
            ids.add(doc["id"])
            for i, paragraph in enumerate(doc["text"].splitlines(), 1):
                words = paragraph.split()
                for start in range(0, len(words), 120):
                    excerpt = " ".join(words[start:start+120])
                    counts = Counter(tokens(excerpt))
                    if counts:
                        hit = {key: doc[key] for key in ("id", "title", "source")}
                        hit.update(text=excerpt, passage=f"{i}.{start//120+1}")
                        self.opening.setdefault(doc["id"], hit)
                        self.passages.append((hit, counts, sum(counts.values())))
        if not self.passages:
            raise ValueError("Acervo sem trechos pesquisáveis")
        self.mean = sum(length for _, _, length in self.passages)/len(self.passages)
        postings = defaultdict(list)
        for position, (_, counts, length) in enumerate(self.passages):
            norm = 1.2 * (.25 + .75 * length / self.mean)
            for term, count in counts.items():
                postings[term].append((position, count, norm))
        self.postings = dict(postings)

    def search(self, query, k=5, min_score=0):
        if k < 1 or min_score < 0:
            raise ValueError("k deve ser positivo e min_score não negativo")
        scores = defaultdict(list)
        n = len(self.passages)
        for term in sorted(set(tokens(query))):
            occurrences = self.postings.get(term, ())
            df = len(occurrences)
            weight = math.log1p((n - df + .5) / (df + .5))
            for position, count, norm in occurrences:
                scores[position].append(weight * 2.2 * count / (count + norm))

        best = {}
        for position in sorted(scores):
            score = sum(scores[position])
            if score >= min_score:
                hit = self.passages[position][0]
                current = best.get(hit["id"])
                if current is None or score > current["score"]:
                    best[hit["id"]] = dict(hit, score=score)
        return sorted(best.values(), key=lambda hit: (-hit["score"], hit["id"]))[:k]


def decode_jsonl(raw):
    with io.StringIO(raw.decode("utf-8-sig"), newline=None) as source:
        for number, line in enumerate(source, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"JSON inválido na linha {number}") from exc
            if not isinstance(row, dict):
                raise ValueError(f"Esperado objeto JSON na linha {number}")
            for key in DOCUMENT_FIELDS:
                value = row.get(key)
                if isinstance(value, str):
                    try:
                        value.encode("utf-8")
                    except UnicodeEncodeError as exc:
                        raise ValueError(f"Unicode inválido no campo {key} da linha {number}") from exc
            yield row


def read_jsonl(path):
    return list(decode_jsonl(Path(path).read_bytes()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("corpus")
    parser.add_argument("pergunta")
    parser.add_argument("-k", type=int, default=5)
    parser.add_argument("--min-score", type=float, default=0)
    args = parser.parse_args()
    hits = Search(read_jsonl(args.corpus)).search(args.pergunta, args.k, args.min_score)
    print(json.dumps(dict(status="encontrado" if hits else "sem_trechos", resultados=hits),
                     ensure_ascii=False, indent=2))
