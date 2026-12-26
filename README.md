# GovRAG

Busca trechos da LGPD com artigo, identificador de trecho e fonte oficial. Esta primeira fase usa BM25 por trecho e apresenta até um resultado por artigo. Executa localmente em Python 3.10+ e usa apenas a biblioteca padrão.

```sh
python govrag.py lgpd.jsonl "Quais sanções incluem advertência e multa simples?" -k 3
python avaliar.py lgpd.jsonl perguntas.jsonl
python -m unittest
```

O acervo contém 81 artigos extraídos da [versão atualizada da LGPD na Câmara dos Deputados](https://www2.camara.leg.br/legin/fed/lei/2018/lei-13709-14-agosto-2018-787077-normaatualizada-pl.html). Para atualizar, baixe o HTML oficial e passe-o a `python fontes.py fonte.html lgpd.jsonl`. Cada registro guarda o SHA-256 do HTML de origem para identificar a cópia usada. O extrator depende da estrutura da página. Ao atualizar, revise a redação, as notas legislativas e os trechos extraídos.

## Reutilizar em outro projeto

Passe outro arquivo UTF-8 JSONL à CLI ou importe `Search` e `read_jsonl`. Cada linha deve conter `id` único, `title`, `source` e `text`. Exemplo em [acervo-exemplo.jsonl](acervo-exemplo.jsonl). `search(pergunta, k, min_score)` retorna citações e escores. O escore é lexical e varia por pergunta. Teste o limiar no próprio domínio.

## Avaliação inicial

Em oito perguntas de desenvolvimento com um artigo anotado, o artigo apareceu em primeiro em seis e entre os cinco primeiros em oito. O MRR@5 foi 0,875. Em quatro perguntas fora do escopo, a busca retornou lista vazia em três. A amostra é pequena e serve para desenvolvimento. O resultado por artigo não garante que o trecho recuperado responda à pergunta.

O sistema retorna trechos e ainda não gera respostas. Consulte a fonte antes de aplicar uma interpretação jurídica. A avaliação independente e a comparação semântica ficam para a fase 2.
