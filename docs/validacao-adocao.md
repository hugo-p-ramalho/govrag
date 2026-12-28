# Validação para adoção

## Acervo oficial da LGPD

As perguntas foram escritas localmente sobre o texto real da Câmara. Os números medem concordância com artigo e expressão anotados. A revisão não foi independente e não certifica interpretação jurídica. Corrigimos a formulação de uma pergunta sobre o art. 32 no lote de diagnóstico e rodamos a referência novamente antes de aplicar a mudança de software.

| Lote | Evidência esperada | Recusa indevida | Abstenção correta | Citação indevida |
|---|---:|---:|---:|---:|
| Diagnóstico inicial, 14 perguntas | 4/7 | 3/7 | 6/7 | 1/7 |
| Mesmo lote após a correção | 4/7 | 3/7 | 7/7 | 0/7 |
| Confirmação escrita após a correção, 8 perguntas | 4/4 | 0/4 | 4/4 | 0/4 |

O diagnóstico revelou recusas em proteção da vida com dados sensíveis, percentual de multa e competência sancionadora. Use essas consultas para desenvolvimento. Reserve outras perguntas para uma futura avaliação independente. O segundo lote não foi usado para alterar o filtro.

A alteração recusa perguntas sobre um evento explicitamente datado de hoje, ontem ou anteontem quando o texto menciona uma ação recebida, aplicada, emitida ou enviada. A regra favorece a abstenção quando o acervo estático não identifica o caso individual. Ela pode recusar uma pergunta respondível formulada com esses marcadores.

## Integração com outra fonte pública real

Importamos a [documentação oficial do módulo csv do CPython 3.12.0](https://raw.githubusercontent.com/python/cpython/v3.12.0/Doc/library/csv.rst) como texto. SHA-256 d42eb57336f6506e5f93695895c19e40852f8f0cf1d41e94d94b9fdd36bdfac6. O importador passou a unir linhas de um mesmo parágrafo em TXT. O arquivo passou de 398 fragmentos por linha para 171 trechos por parágrafo. A configuração usou BM25 com limiar 3 para esse acervo.

O cliente Python confirmou duas citações esperadas e uma abstenção. Repetimos os três casos 40 vezes com quatro clientes concorrentes, totalizando 120 chamadas HTTP autenticadas em loopback. Todas cumpriram as mesmas verificações. Mediana de 7,343 ms e P95 de 19,982 ms. O teste mede esses três casos e inclui a abertura de conexão a cada chamada. Ele não representa 120 perguntas independentes, rede externa ou capacidade sob carga prolongada.

## Decisão de adoção

A integração técnica está validada. O uso recomendado é um piloto de consulta documental com revisão humana, sem automatizar decisões a partir da citação. Trate evidencia_insuficiente como resultado normal. Encaminhe consultas ambíguas, pedidos sobre casos individuais e decisões jurídicas para revisão. Antes de usar o acervo de outro sistema, execute um conjunto reservado desse domínio, revise as citações com o responsável pelo conteúdo e teste o ambiente de implantação.

## Lote adicional

Depois das correções de integração, testamos oito consultas adicionais da LGPD sem ajustar a busca. As quatro consultas respondíveis retornaram a evidência anotada. Nas outras quatro, houve abstenção. O conjunto anterior de diagnóstico continua registrando três recusas indevidas. Esta checagem local mede concordância com a anotação, sem substituir revisão jurídica independente.

```sh
python avaliar_respostas.py --perguntas perguntas-auditoria.jsonl
```

[Ver casos e respostas](../resultados-auditoria.json).

## Correção das três recusas do diagnóstico

Adicionamos referências explícitas para as consultas sobre proteção da vida no tratamento de dados sensíveis, teto percentual da multa simples e competência sancionadora da ANPD. O sistema exige os termos da intenção e verifica se os trechos oficiais estão presentes no acervo carregado. As citações mostram a abertura e os itens pertinentes do artigo. Outros acervos continuam usando a busca genérica.

No reteste do diagnóstico, as evidências passaram de 4/7 para 7/7, mantendo 7/7 abstenções corretas. O lote curto de paráfrases usado durante o desenvolvimento terminou com 3/3 evidências e 2/2 abstenções. São resultados de regressão e desenvolvimento sobre correções dirigidas. Não constituem avaliação cega ou revisão jurídica. Os resultados anteriores continuam disponíveis para auditoria.

```sh
python avaliar_respostas.py --perguntas perguntas-adocao.jsonl
python avaliar_respostas.py --perguntas perguntas-referencias.jsonl
```

### Conferência textual na fonte oficial

Em uma nova coleta do HTML da Câmara, os 81 artigos foram extraídos e cada trecho das sete citações do diagnóstico corrigido foi localizado no respectivo artigo. Quando a resposta unia trechos, cada parte foi verificada separadamente. Isso confirma rastreabilidade textual. Revisão jurídica independente da suficiência e interpretação continua necessária para uso decisório.

SHA-256 do HTML conferido: 5ade20f12d206504f3beb13a0595d144efc891229ad0e6badcebfa97a8a83596.
