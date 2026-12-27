"""Avalia evidências anotadas e exporta a referência sem busca para revisão."""
import argparse
from collections import Counter
import json

from govrag import Search, read_jsonl
from respostas import Ollama, answer


def evaluate(index, questions, generator=None):
    counts, details = Counter(), []
    for item in questions:
        question = item["pergunta"]
        result = answer(index, question, generator=generator)
        if result["status"] == "falha_gerador":
            label = "falha_gerador"
        elif result["status"] == "evidencia_insuficiente":
            label = "abstencao_correta" if item["id"] is None else "abstencao_indevida"
        elif item["id"] is None:
            label = "citacao_fora_do_escopo"
        elif (result["fonte"]["id"] == item["id"]
              and item["evidencia"].casefold() in result["citacao"].casefold()):
            label = "evidencia_esperada"
        else:
            label = "evidencia_divergente"
        counts[label] += 1
        row = dict(pergunta=question, avaliacao=label, resultado=result)
        if generator is not None:
            try:
                row["sem_busca_para_revisao"] = generator(question)
            except (ValueError, OSError):
                row["sem_busca_para_revisao"] = None
        details.append(row)
    return dict(totais=dict(counts), casos=details)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--ollama")
    args = cli.parse_args()
    print(json.dumps(evaluate(Search(read_jsonl("lgpd.jsonl")),
                              read_jsonl("perguntas-respostas.jsonl"),
                              Ollama(args.ollama) if args.ollama else None),
                     ensure_ascii=False, indent=2))
