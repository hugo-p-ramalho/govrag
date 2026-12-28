"""Referências específicas da LGPD para três consultas de baixa cobertura lexical."""
from fontes import URL


def reference_for(index, terms):
    if ({"dados", "sensiveis", "vida"} <= terms
            and terms & {"tratamento", "tratar"}
            and terms & {"integridade", "incolumidade", "proteger", "protecao"}):
        article = "11"
        anchors = ("Art. 11.", "sem fornecimento de consentimento",
                   "proteção da vida ou da incolumidade física")
    elif ({"multa", "simples", "faturamento"} <= terms
          and terms & {"percentual", "porcentagem", "teto", "maximo"}):
        article = "52"
        anchors = ("Art. 52.", "multa simples, de até 2%")
    elif ("sancoes" in terms and terms & {"fiscaliza", "fiscalizar", "fiscalizacao"}
          and terms & {"aplica", "aplicar", "aplicacao"}
          and terms & {"dados", "lgpd"} and terms & {"quem", "competencia"}):
        article = "55-J"
        anchors = ("Compete à ANPD", "fiscalizar e aplicar sanções")
    else:
        return []

    candidates = [hit for hit, _, _ in index.passages
                  if hit["id"] == f"lgpd-art-{article}" and hit["source"] == URL]
    matches = []
    for anchor in anchors:
        matching = [hit for hit in candidates if anchor in hit["text"]]
        if len(matching) != 1:
            return []
        matches.append(matching[0])
    hit = dict(matches[0])
    hit["text"] = "\n[…]\n".join(row["text"] for row in matches)
    hit["passage"] = " + ".join(row["passage"] for row in matches)
    return [hit]
