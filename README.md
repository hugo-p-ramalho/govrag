# GovRAG

Busca trechos da LGPD com artigo, identificador de trecho e fonte oficial. Esta primeira fase usa BM25 por trecho e apresenta até um resultado por artigo. Executa localmente em Python 3.10+ e usa apenas a biblioteca padrão.

```sh
python govrag.py lgpd.jsonl "Quais sanções incluem advertência e multa simples?" -k 3
python avaliar.py lgpd.jsonl perguntas.jsonl
python -m unittest test_govrag test_respostas
```

O acervo contém 81 artigos extraídos da [versão atualizada da LGPD na Câmara dos Deputados](https://www2.camara.leg.br/legin/fed/lei/2018/lei-13709-14-agosto-2018-787077-normaatualizada-pl.html). Para atualizar, baixe o HTML oficial e passe-o a `python fontes.py fonte.html lgpd.jsonl`. Cada registro guarda o SHA-256 do HTML de origem para identificar a cópia usada. O extrator depende da estrutura da página. Ao atualizar, revise a redação, as notas legislativas e os trechos extraídos.

## Reutilizar em outro projeto

Passe outro arquivo UTF-8 JSONL à CLI ou importe `Search` e `read_jsonl`. Cada linha deve conter `id` único, `title`, `source` e `text`. Exemplo em [acervo-exemplo.jsonl](acervo-exemplo.jsonl). `search(pergunta, k, min_score)` retorna citações e escores. O escore é lexical e varia por pergunta. Teste o limiar no próprio domínio.

## Avaliação inicial

Em oito perguntas de desenvolvimento com um artigo anotado, o artigo apareceu em primeiro em seis e entre os cinco primeiros em oito. O MRR@5 foi 0,875. Em quatro perguntas fora do escopo, a busca retornou lista vazia em três. A amostra é pequena e serve para desenvolvimento. O resultado por artigo não garante que o trecho recuperado responda à pergunta.

O sistema retorna trechos e ainda não gera respostas. Consulte a fonte antes de aplicar uma interpretação jurídica. A comparação semântica está na etapa 2.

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

## Etapa 3 | Respostas com evidência

```sh
python respostas.py lgpd.jsonl "Quem deve indicar o encarregado pelo tratamento?"
python avaliar_respostas.py
python -m unittest test_govrag test_respostas
```

O modo padrão retorna um trecho literal com identificação da fonte. Em dez perguntas novas, encontrou a evidência anotada em 6/6 consultas respondíveis e se absteve em 3/4 fora do acervo. A quarta recebeu um trecho irrelevante. O limiar vem da etapa 2. O teste verifica o artigo e uma expressão anotada, sem revisão humana independente.

Para usar outro acervo, importe answer e Search ou informe seu JSONL por CLI. Reavalie o limiar antes de reutilizar. As citações literais ajudam a auditar a saída, mas o teste de literalidade não garante relevância.

O adaptador opcional Ollama usa um modelo instalado localmente, com temperatura zero. Sem busca, exporta texto sem verificação para revisão manual. Com busca, só aceita trechos literais das evidências enviadas. Execute `python avaliar_respostas.py --ollama NOME_DO_MODELO` para produzir respostas pareadas nas mesmas perguntas. Revise a fidelidade e a completude da condição sem busca manualmente. O adaptador foi coberto com um gerador simulado. O experimento posterior com Qwen local está documentado abaixo.

## Etapa 4 | Integrar ao seu projeto

[Guia de integração com acervo próprio, exemplos HTTP e Python e benchmark](docs/integracao.md).

Instale o servidor em um ambiente virtual Python 3.12 e inicie em loopback.

```sh
python -m pip install -r requirements-api.txt
python -m uvicorn api:create_app --factory --host 127.0.0.1
python cliente.py "Quem deve indicar o encarregado pelo tratamento?"
```

O cliente roda em outro terminal. A documentação OpenAPI fica em http://127.0.0.1:8000/docs. A rota POST /v1/consultas recebe JSON com o campo pergunta. A resposta tem status citacao com texto e fonte, ou evidencia_insuficiente. Chave inválida retorna 401, entrada inválida retorna 422, citação inválida do gerador retorna 502 e indisponibilidade do gerador retorna 503. Outro aplicativo pode importar consultar de cliente.py ou chamar o endpoint diretamente.

Configure GOVRAG_ACERVO com um caminho para seu JSONL, e GOVRAG_LIMIAR com um limiar validado nesse acervo. O índice é montado no início do serviço. Reinicie para aplicar alterações. Para testar acervo-exemplo.jsonl, use limiar 0 e consulte “código de rastreio”. Para ativar Ollama, defina GOVRAG_OLLAMA_MODEL. O modo opcional espera Ollama no mesmo ambiente de rede da API. No Docker padrão, o loopback não alcança o Ollama no host.

Configure GOVRAG_API_KEY em servidor e cliente. Defina GOVRAG_REQUIRE_KEY=1 para exigir a presença da chave ao iniciar. Use TLS e proteja o serviço inteiro com controle de acesso quando sair do loopback. Uma instância atende um único acervo e não oferece isolamento por usuário. Para dados privados, mantenha instâncias e acervos separados conforme as permissões da organização.

Para rodar os testes, instale também `httpx==0.28.1` e execute `python -m unittest`. O teste de integração verifica resposta com fonte, abstenção, entrada inválida e acesso por chave. A avaliação semântica opcional continua em requirements.txt.

## Demonstração visual

Com a API em execução, abra /painel/ para consultar o acervo. A página de avaliação resume os experimentos. [Ver revisão e limites](docs/revisao.md).

![Captura da consulta à LGPD com artigo e fonte](docs/consulta.png)

[Ver captura da avaliação](docs/avaliacao.png).

O Dockerfile empacota API, interface e acervo público. Use `docker build -t govrag .` e `docker run --rm -p 127.0.0.1:8000:8000 govrag`. O GitHub Actions roda testes e verifica a imagem Docker com consulta autenticada e painel. Validei a imagem local com um acervo montado e uma chamada autenticada.

## Filtro de relevância

Além do limiar BM25, o modo de resposta exige que o trecho contenha pelo menos metade dos termos distintos da consulta após normalização e remoção de palavras comuns. Se nenhuma evidência passar, retorna evidencia_insuficiente. A busca bruta continua acessível para auditoria.

Na reexecução das dez consultas da fase 3, o filtro preservou as seis evidências esperadas e eliminou a citação indevida original. Em seis consultas adicionais, retornou as três evidências esperadas e se absteve nas três consultas fora do acervo. Esse filtro pode rejeitar paráfrases com pouco vocabulário em comum e ainda pode aceitar coincidências lexicais. Valide novamente ao trocar o acervo.

## Comparação com um modelo público

Executei Qwen2.5-0.5B-Instruct em CPU com llama.cpp b13726 e os pesos públicos [GGUF Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF). Usei as seis perguntas de perguntas-relevancia.jsonl. A comparação com recuperação inclui o filtro BM25 e a verificação de citações do GovRAG. A condição sem recuperação foi revisada manualmente e não produz fontes.

| Configuração | Consultas respondíveis (3) | Consultas externas (3) |
|---|---|---|
| GovRAG extrativo | 3 evidências esperadas | 3 abstenções |
| Qwen com recuperação e verificação | 0 evidências, 2 recusas indevidas e 1 falha do gerador | 3 abstenções do filtro antes de invocar o modelo |
| Qwen sem recuperação | 2 respostas compatíveis sem fonte e 1 abstenção indevida | 2 abstenções e 1 resposta fora do acervo |

Mantive o extrativo como padrão. A amostra não permite generalizar para outros modelos ou acervos. Consulte resultados-qwen.json para as saídas pareadas. Para reproduzir, execute llama-server com o modelo, alias qwen2.5-0.5b e porta 18848 em loopback e rode:

```sh
python avaliar_respostas.py --llamacpp qwen2.5-0.5b --perguntas perguntas-relevancia.jsonl
```

## Avaliação de contexto e ambiguidades

No conjunto adicional perguntas-contexto.jsonl, o filtro padrão retornou 3/4 evidências esperadas e se absteve em 3/4 consultas sem resposta determinada. A consulta ambígua sobre “isso” recebeu uma citação indevida. Aumentar a cobertura lexical de 50% para 70% eliminou esse caso na amostra, mas reduziu as evidências corretas de 3/4 para 1/4. Mantivemos 50%. A regra de cobertura não substitui um verificador de relevância semântica.

Reproduza com `python avaliar_respostas.py --perguntas perguntas-contexto.jsonl`. Para o comparativo, acrescente `--cobertura .7`.

### Correção dos casos de contexto

Perguntas que pedem para fazer, usar ou aplicar algo apontado apenas por “isso”, “isto” ou “aquilo” recebem abstenção. Quando a busca recupera um inciso ou alínea e nenhum trecho passa no filtro sozinho, o GovRAG pode avaliar o item junto com a abertura do mesmo artigo. Nesse caso, identifica ambos os trechos e marca a separação na citação. Esse caminho usa aproximação lexical por prefixos e exige apoio também na abertura do artigo.

Os oito casos de perguntas-contexto.jsonl passaram na reexecução após a correção. Os conjuntos anteriores mantiveram seus resultados. Trata-se de uma validação de regressão sobre casos conhecidos. Ainda podem ocorrer erros em perguntas ambíguas ou paráfrases diferentes.

## Validação para uso em outro sistema

[Veja as perguntas, métricas e critérios para adoção](docs/validacao-adocao.md). A integração foi testada com um segundo acervo público real, a documentação do módulo csv do Python. A avaliação da LGPD mostrou recusas indevidas que ainda exigem revisão antes do uso automatizado.

Resultados do gerador publicados antes da revisão de qualidade mantêm a classificação histórica. As avaliações novas separam citação inválida, falha do gerador e abstenção. A checagem por artigo e expressão continua aproximada. Antes de uso decisório, faça revisão independente dos trechos e do domínio.
