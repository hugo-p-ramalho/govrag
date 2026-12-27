"""Mede a busca em memória ou a integração HTTP em loopback."""
import argparse
import json
import math
from statistics import median
from time import perf_counter

from cliente import consultar
from govrag import Search, read_jsonl


def measure(operation, questions, rounds):
    samples = []
    for _ in range(rounds):
        for question in questions:
            start = perf_counter()
            operation(question)
            samples.append((perf_counter() - start) * 1000)
    samples.sort()
    return {"consultas": len(samples), "mediana_ms": round(median(samples), 3),
            "p95_ms": round(samples[math.ceil(.95 * len(samples)) - 1], 3)}


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--url")
    cli.add_argument("--rodadas", default=50, type=int)
    args = cli.parse_args()
    if args.rodadas < 1:
        cli.error("--rodadas deve ser positivo")
    questions = [q["pergunta"] for q in read_jsonl("perguntas-respostas.jsonl")]
    if args.url:
        import os
        key = os.getenv("GOVRAG_API_KEY")

        def operation(question):
            return consultar(args.url, question, key)
    else:
        search = Search(read_jsonl("lgpd.jsonl"))
        operation = search.search
    print(json.dumps(measure(operation, questions, args.rodadas)))
