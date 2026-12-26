"""Mede recuperação em perguntas de desenvolvimento."""
import json
import sys

from govrag import Search, read_jsonl


def evaluate(index, questions, k=5):
    ranks, outside = [], []
    for item in questions:
        hits = index.search(item["pergunta"], k)
        article = item["artigo"]
        if article is None:
            outside.append(not hits)
        else:
            ranks.append(next((i for i, hit in enumerate(hits, 1)
                               if hit["id"] == f"lgpd-art-{article}"), 0))
    return dict(respondiveis=len(ranks), fora_do_escopo=len(outside),
                hit_at_1=ranks.count(1)/len(ranks), hit_at_k=sum(map(bool, ranks))/len(ranks),
                mrr_at_k=sum(1/r for r in ranks if r)/len(ranks),
                abstencoes_corretas=sum(outside), posicoes=ranks, k=k)


if __name__ == "__main__":
    print(json.dumps(evaluate(Search(read_jsonl(sys.argv[1])), read_jsonl(sys.argv[2])),
                     indent=2))
