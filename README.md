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

## Etapa 2 | Comparação de recuperação

```sh
python -m pip install -r requirements.txt
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python comparar.py lgpd.jsonl perguntas.jsonl perguntas-teste.jsonl
```

A comparação usa BM25, análise semântica latente (TF-IDF e SVD) e fusão por posição (RRF). O SVD é ajustado apenas no acervo. Para cada método, o limiar maximiza a soma da taxa de recuperação do artigo esperado entre cinco resultados e da taxa de abstenção fora do escopo no desenvolvimento. Empates favorecem a recuperação e depois o menor limiar. O teste contém outros artigos e perguntas fora do acervo. Reserve novas perguntas para experimentos futuros.

| Método com limiar | Artigo no top 5 | MRR@5 | Abstenções corretas | Recusas indevidas |
|---|---:|---:|---:|---:|
| BM25 | 8/8 | 0,713 | 2/4 | 0/8 |
| LSA | 7/8 | 0,604 | 0/4 | 0/8 |
| Híbrido | 7/8 | 0,604 | 0/4 | 0/8 |

Sem limiar, BM25 retornou trechos para as quatro perguntas fora do escopo. Mantemos BM25 para a próxima etapa. O resultado descreve uma amostra pequena e mede relevância por artigo. Ainda falta verificar se o trecho sustenta cada resposta. O escore não é uma probabilidade e o limiar precisa ser reavaliado ao trocar o acervo. As latências do relatório excluem a construção do índice e variam por máquina.
