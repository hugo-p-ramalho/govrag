# Integração com outros sistemas

## Teste com um acervo próprio

Crie um JSONL UTF-8 com um documento por linha. Cada documento deve ter id único, title, source e text. Use quebras de linha no campo text para separar parágrafos. O GovRAG divide parágrafos longos em trechos. O campo source deve indicar o documento ou sua URL.

```sh
GOVRAG_ACERVO=acervo-exemplo.jsonl GOVRAG_LIMIAR=0 GOVRAG_API_KEY=teste-local GOVRAG_REQUIRE_KEY=1 python -m uvicorn api:create_app --factory --host 127.0.0.1
```

Em outro terminal, execute

```sh
curl --fail-with-body http://127.0.0.1:8000/v1/consultas \
  -H 'Content-Type: application/json' \
  -H 'X-API-Key: teste-local' \
  -d '{"pergunta":"código de rastreio"}'
```

A resposta esperada contém status citacao, o trecho e fonte.id igual a entregas. Uma pergunta sobre fotossíntese retorna status evidencia_insuficiente com HTTP 200. Trate a abstenção como um resultado normal e ofereça reformulação ou revisão humana.

```python
import os

from cliente import consultar

resultado = consultar("http://127.0.0.1:8000", "código de rastreio",
                      chave=os.environ["GOVRAG_API_KEY"])
if resultado["status"] == "citacao":
    print(resultado["citacao"], resultado["fonte"]["source"])
```

Para Java, JavaScript e outros clientes, use o mesmo JSON e consulte /openapi.json para o contrato. Guarde a chave no backend do sistema integrador. O cliente Python tem timeout e propaga erros HTTP. Trate 401 como problema de credencial, 422 como entrada inválida e 503 como indisponibilidade do gerador opcional.

O limiar zero acima serve para o exemplo sintético. Ajuste-o em consultas de desenvolvimento do acervo real e meça a abstenção em um conjunto separado. A chave de exemplo também precisa ser substituída. Em rede, use HTTPS e controle de acesso. O índice carrega na inicialização. Para atualizar, troque o arquivo e reinicie o serviço. Uma instância atende um único acervo. Os adaptadores de geração consultam diretamente o serviço em loopback, sem proxy ou redirecionamentos.

## Latência

O índice invertido do BM25 guarda a lista de trechos de cada termo. A consulta pontua apenas os trechos que compartilham termos com a pergunta. Em 34 perguntas dos três conjuntos do projeto, a versão otimizada manteve ordem, citações e escores idênticos aos anteriores.

| Medição local | Consultas | Mediana | P95 |
|---|---:|---:|---:|
| BM25 antes | 2.000 | 0,476 ms | 0,799 ms |
| BM25 com índice invertido | 2.000 | 0,055 ms | 0,175 ms |
| API HTTP extrativa em loopback | 500 | 1,619 ms | 4,897 ms |

Medições sequenciais sobre 81 artigos com perguntas repetidas. O tempo de inicialização, a rede externa, a concorrência e a geração por LLM ficaram fora do teste. Reproduza com benchmark.py. A opção --url mede HTTP e inclui a abertura de conexão por chamada.

### Importação de Markdown ou texto

Use `python importar_acervo.py exemplos/entregas.md` para validar e pré-visualizar até cinco trechos. Acrescente `--saida meu-acervo.jsonl` para salvar. Cada arquivo gera um documento. Use nomes base distintos e UTF-8. O título e o identificador vêm do nome base. A conversão mantém a marcação como texto, junta linhas corridas do mesmo parágrafo e preserva fronteiras de títulos, listas e blocos de código.

A rota de consulta inclui o cabeçalho X-GovRAG-Corpus-Version com o SHA-256 do JSONL carregado. Ele também acompanha respostas de abstenção bem-sucedidas. Registre esse identificador junto da citação para rastrear a versão do acervo. O formato do corpo JSON continua igual.

O cliente Python pode devolver a versão do acervo com `consultar(url, pergunta, chave=chave, incluir_versao=True)`. Nesse modo, o resultado inclui versao_acervo. O padrão preserva o formato anterior. As consultas bem-sucedidas incluem Cache-Control: no-store. A API e a CLI compartilham o leitor de acervos e identificam a linha em caso de JSON inválido, registro que não seja um objeto ou escape Unicode incompatível com UTF-8 em um campo obrigatório.
