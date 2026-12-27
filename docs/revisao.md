# Revisão do GovRAG

| Compromisso | Evidência e situação |
|---|---|
| Fonte pública real | 81 artigos extraídos do texto atualizado da LGPD na Câmara. O hash identifica o HTML utilizado. |
| Busca lexical, semântica e híbrida | BM25, LSA e RRF comparadas no mesmo conjunto reservado. BM25 liderou nesta amostra. |
| Respostas verificáveis | Trechos literais, artigo, identificador e URL. O teste de literalidade não prova relevância ou interpretação correta. |
| Avaliação de abstenção | Seis evidências esperadas em seis consultas respondíveis. Três abstenções corretas em quatro consultas externas. |
| Comparação com LLM | Adaptador local e protocolo implementados. Qwen2.5-0.5B-Instruct executado localmente. Consulte a comparação no README. |
| Reutilização | API, cliente Python, acervo sintético, configuração externa e autenticação da consulta. |
| Interfaces | Consulta em /painel/, avaliação em /painel/avaliacao.html e OpenAPI em /docs. |
| Portfólio | Capturas, texto para LinkedIn e guia local. Repositório remoto depende de um destino acessível. |

As amostras são pequenas. Preserve novos conjuntos para testes após mudanças de modelo ou limiar. A aplicação serve como consulta documental. Para implantar com dados próprios, isole os acervos, use TLS e configure autenticação na infraestrutura.
