# GovRAG

Objetivo: consultar e avaliar evidências da LGPD com componentes reutilizáveis.

Etapas 1 e 2 concluídas. comparar.py implementa LSA, RRF e avaliação com limiar por método. perguntas-teste.jsonl contém o teste reservado. resultados-fase2.json registra a comparação.

Decisão: manter BM25 para a geração. Ainda retornou evidências para duas consultas fora do escopo. Não tratar recuperação como confirmação de resposta.

Próxima etapa: implementar gerador local por interface configurável e comparar respostas com e sem recuperação. Criar conjunto novo para citar, verificar fidelidade e medir abstenção, pois o teste de recuperação já foi usado.

Validação: testes unitários da etapa 1 e repetição das métricas da etapa 2 sem comparar latência. Saldo da janela de cinco horas indisponível.

Etapa 3 concluída para modo extrativo. respostas.py expõe answer e um adaptador Ollama em loopback. avaliar_respostas.py registra evidências e exporta saídas pareadas quando há modelo instalado. Cinco testes passaram. A base de avaliação nova tem seis perguntas respondíveis e quatro externas. Seis citações esperadas, três abstenções corretas e uma citação indevida. Não foi executada inferência com um LLM real. Próxima etapa: API reutilizável, cliente Python, teste HTTP e documentação de execução. Saldo da janela de cinco horas continua indisponível.

Etapa 4 concluída. api.py fornece fábrica FastAPI com acervo, limiar, modelo e chave configuráveis. cliente.py oferece integração HTTP sem dependências. Sete testes passaram. Servidor local e cliente testados ponta a ponta com acervo sintético e chave. Empacotamento local. Comparação gerativa real e publicação externa pendentes.

Revisão posterior: interface de consulta, tela de avaliação, capturas, README, Dockerfile, workflow e texto de LinkedIn preparados. Chromium validou citação, abstenção e largura de 360 px. GitHub recusou createRepository pela integração. Publicação e execução do CI remoto pendentes. A execução com LLM real continua pendente.

Fechamento local de portfólio: BM25 com índice invertido, paridade exata em 34 consultas, guia de integração e benchmark. Docker executado com painel e consulta autenticada usando acervo montado, raiz somente leitura e UID 10001. Próximos passos externos: destino GitHub acessível, CI remoto e LinkedIn. Avaliação com LLM real permanece pendente. Saldo da janela de cinco horas indisponível.

Atualização: filtro de cobertura lexical, oito testes e comparação local Qwen2.5-0.5B-Instruct. O modo extrativo continua padrão. Sete abstenções corretas nas duas amostras com filtro. A tentativa de abrir o GitHub pelo navegador falhou antes da navegação. Sem publicação.

Adicionamos importação MD/TXT com prévia, versão SHA-256 no cabeçalho HTTP e avaliação de exceções e perguntas ambíguas. O filtro de 70% eliminou uma citação indevida e perdeu duas evidências na comparação, por isso mantivemos 50%. O GitHub recusou criar o repositório. CI remoto e LinkedIn pendentes.

Correção local: perguntas com referência a ação não identificada agora se abstêm. Incisos podem recuperar a abertura do mesmo artigo quando ela fornece contexto lexical suficiente. O conjunto de contexto passou de 3 evidências esperadas e 3 abstenções corretas para 4 e 4. Conjuntos anteriores inalterados. Nenhuma tentativa de publicação.

Adoção: a validação de 14 perguntas LGPD revelou 3 recusas indevidas e 1 citação indevida. Após correção do caso individual, 4/7 evidências e 7/7 abstenções no reteste. Lote posterior de 8 perguntas obteve 4/4 e 4/4. Integração com documentação pública CPython, 120 chamadas locais em quatro clientes. Pendente validar acervo alvo com revisão de domínio. Nenhuma publicação.

Três recusas do diagnóstico corrigidas com referências limitadas ao acervo oficial LGPD. Reteste 7/7 evidências e 7/7 abstenções. Lote de desenvolvimento de paráfrases 3/3 evidências e 2/2 abstenções. Cinco relatórios anteriores reproduzidos. A revisão legal independente continua fora da validação local.
