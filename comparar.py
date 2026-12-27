"""Comparação local de recuperação e abstenção."""
import argparse
import json
from statistics import median
from time import perf_counter

import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import normalize

from govrag import Search, read_jsonl, tokens


class Comparison:
    def __init__(self, documents):
        self.lexical = Search(documents)
        self.hits = [hit for hit, _, _ in self.lexical.passages]
        self.vectorizer = TfidfVectorizer(analyzer=tokens)
        matrix = self.vectorizer.fit_transform(hit["text"] for hit in self.hits)
        self.svd = TruncatedSVD(n_components=min(96, matrix.shape[1]), random_state=42)
        self.vectors = normalize(self.svd.fit_transform(matrix))

    def search(self, query, method, k=5):
        if method == "bm25":
            return self.lexical.search(query, k)
        encoded = normalize(self.svd.transform(self.vectorizer.transform([query])))[0]
        scores = self.vectors @ encoded
        semantic = {}
        for i in np.argsort(-scores, kind="stable"):
            if scores[i] <= 0:
                break
            hit = self.hits[i]
            semantic.setdefault(hit["id"], dict(hit, score=float(scores[i])))
            if len(semantic) == max(k, 20):
                break
        if method == "lsa":
            return list(semantic.values())[:k]
        if method != "hibrida":
            raise ValueError("Método desconhecido")
        merged = {}
        for ranking in (self.lexical.search(query, 20), semantic.values()):
            for rank, hit in enumerate(ranking, 1):
                row = merged.setdefault(hit["id"], dict(hit, score=0.0))
                row["score"] += 1 / (60 + rank)
        return sorted(merged.values(), key=lambda row: (-row["score"], row["id"]))[:k]


def evaluate(rows, threshold):
    ranks = []
    outside, abstain, refused = 0, 0, 0
    for article, hits in rows:
        accepted = bool(hits) and hits[0]["score"] >= threshold
        if article is None:
            outside += 1
            abstain += not accepted
        else:
            refused += not accepted
            ranks.append(next((i for i, hit in enumerate(hits, 1)
                               if hit["id"] == f"lgpd-art-{article}"), 0) if accepted else 0)
    return dict(top1=ranks.count(1), top5=sum(map(bool, ranks)), mrr5=sum(
        1/r for r in ranks if r)/len(ranks), respondiveis=len(ranks),
        fora_do_escopo=outside, abstencoes_corretas=abstain, recusas_indevidas=refused)


def select_threshold(dev):
    candidates = [0, *(np.nextafter(hits[0]["score"], np.inf) for _, hits in dev if hits)]

    def objective(value):
        m = evaluate(dev, value)
        return (m["top5"]/m["respondiveis"] + m["abstencoes_corretas"]/m["fora_do_escopo"],
                m["top5"], -value)

    return float(max(candidates, key=objective))


def run(corpus, dev, test):
    idx = Comparison(corpus)
    results = {}
    for method in ("bm25", "lsa", "hibrida"):
        d = [(item["artigo"], idx.search(item["pergunta"], method)) for item in dev]
        threshold = select_threshold(d)
        measured = []
        times = []
        for item in test:
            start = perf_counter()
            hits = idx.search(item["pergunta"], method)
            times.append((perf_counter()-start)*1000)
            measured.append((item["artigo"], hits))
        results[method] = dict(limiar=threshold, sem_limiar=evaluate(measured, 0),
                               com_limiar=evaluate(measured, threshold),
                               latencia_mediana_ms=round(median(times), 3))
    return results


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    for name in ("acervo", "desenvolvimento", "teste"):
        cli.add_argument(name)
    args = cli.parse_args()
    print(json.dumps(run(*(read_jsonl(path) for path in
                          (args.acervo, args.desenvolvimento, args.teste))), indent=2))
