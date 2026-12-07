# f2 — Relatórios setoriais com fluxo de agentes de IA

| Campo         | Valor      |
|---------------|------------|
| Status        | Em refinamento |
| Atualizado em | 2026-12-07 |

## Contexto e problema
O analista interno de risco/crédito gasta tempo montando panoramas setoriais a partir de notícias, políticas internas e números agregados. A feature gera um **rascunho de relatório** a partir de um tema livre, com um fluxo simples de agentes de IA, para revisão humana.

**Persona:** analista interno de risco/crédito.
**Domínios afetados:** novo [inteligencia-setorial](../dominios/inteligencia-setorial.md) (suporte). Atualizações de referência em [glossario](../dominios/glossario.md), [compliance-antifraude](../dominios/compliance-antifraude.md) (nota sobre IA/LGPD) e no mapa em [README](../dominios/README.md). Não toca `clientes`, `contas`, `ledger` nem `pagamentos`; não move dinheiro.

## Resultado esperado / critério de sucesso do MVP
Dado um tema, o pipeline gera, em menos de 2 minutos e dentro do teto de custo, um relatório Markdown em `rascunho` com seções coerentes e com ao menos uma fonte de cada tipo (notícia, documento do corpus e métrica setorial). Os testes automatizados rodam com o LLM simulado; um teste manual com a API real valida o ponta a ponta.

## Fluxo principal
1. O analista envia `POST /relatorios` com `{ "tema": "..." }` e `Idempotency-Key`; recebe `202` com o `execucao_id`.
2. A execução roda em segundo plano como um **grafo LangGraph**: o **coordenador** (modelo mais capaz) planeja e delega.
3. **Pesquisador de notícias** busca notícias do tema (web search da Anthropic, com citações e teto de buscas).
4. **Agente de contexto (RAG)** recupera trechos do corpus sintético/público via BM25, com o documento de origem.
5. **Analisador de dados** consulta, por *tool use*, as métricas setoriais agregadas e redige o relatório em Markdown, citando as fontes.
6. O relatório é salvo como `rascunho` e a execução vai a `concluido`.
7. O analista consulta `GET /relatorios/{id}` (estado e documento).
8. Todo o fluxo gera um trace no **Langfuse** (self-hosted), correlacionado com o `X-Request-ID`.

## Fluxos alternativos e erros relevantes
- Mesma `Idempotency-Key` → devolve a execução existente, sem novo custo de LLM.
- Tema vazio ou acima do tamanho máximo → `422`.
- Feature desligada (flag) → `404`/`503` documentado na US 8.
- Falha ou timeout do LLM/web search → retry limitado; persistindo, execução `falhou` com motivo.
- Teto de tokens, buscas ou passos estourado → execução `falhou` com motivo `limite_excedido`.
- Langfuse indisponível ou sem chave → a execução segue normalmente, sem trace.
- Limite de execuções simultâneas atingido → `429`.

## Regras de negócio
- Entrada é **tema livre**; sem entidade (PF/PJ) específica.
- O relatório é sempre `rascunho`; nenhuma decisão automática é derivada dele.
- Notícia e texto buscado são **insumo não confiável** e nunca viram instrução (*prompt injection*).
- Toda afirmação vinda de notícia, documento ou métrica cita a fonte.
- Valores em centavos inteiros e taxas em pontos-base; nunca ponto flutuante.
- Tetos por execução (tokens, buscas web, passos do grafo) e limite de execuções simultâneas são obrigatórios.

## Requisitos regulatórios, antifraude e LGPD
- **Sem dados pessoais** em prompts, corpus, métricas e traces (agregados e dados sintéticos/públicos).
- Envio de conteúdo a provedor externo de LLM é a principal exposição: validar com Compliance e DPO antes de qualquer dado real (Res. CMN 4.893/2021; LGPD). Ver [regulatorio-brasil](../dominios/regulatorio-brasil.md).
- Logs estruturados guardam metadados (agente, tokens, latência, `request_id`, `trace_id`); o conteúdo integral só vai ao Langfuse self-hosted, em dev, com a flag `LANGFUSE_CAPTURE_CONTENT`.
- Chaves (Anthropic, Langfuse) apenas em variáveis de ambiente; nunca em log ou código.
- **Autenticação e autorização dispensadas no MVP por decisão do usuário** (exceção ao `AGENTS.md`, seção 1). Mitigações: feature desligada por padrão, tetos de custo, apenas dados sintéticos. Dívida bloqueante para uso fora de dev.

## Fora de escopo (MVP)
- Relatório sobre entidade específica (cliente PF/PJ) e qualquer dado de `clientes`, `contas`, `ledger`.
- Upload de documentos pelo analista.
- Embeddings e banco vetorial.
- Exportação para PDF/DOCX.
- Fila de jobs (Celery/Redis); streaming de progresso.
- Aprovação/publicação do relatório (fica só `rascunho`).
- Autenticação, autorização, propriedade do relatório por usuário.
- Langfuse Cloud; mascaramento de conteúdo.
- Avaliações automáticas de qualidade (evals) e *prompt management*.

## Dependências
- Feature f1 (esqueleto FastAPI, log estruturado e correlação), concluída.
- Conta/chave da API da Anthropic (inclui web search habilitado).
- Docker Compose para o Langfuse self-hosted (US 7).
- Bibliotecas: `langgraph`, `langfuse`, SDK da Anthropic (decisão final de pacotes na US 2).

## Segmentação de USs
> Apenas listadas aqui; o refinamento técnico acontece em cada US (`docs/us/`).

| # | US | Objetivo | Status |
|---|----|----------|--------|
| 1 | [f2-us1-persistir-metricas-setoriais](../us/f2-us1-persistir-metricas-setoriais.md) | Persistência (escolha do banco), tabela de métricas setoriais e seed sintético. | Pronta para desenvolvimento |
| 2 | [f2-us2-cliente-llm-e-limites](../us/f2-us2-cliente-llm-e-limites.md) | Cliente LLM (Anthropic), configuração, retries e tetos de tokens/buscas/passos. | Pronta para desenvolvimento |
| 3 | [f2-us3-agente-analisador-e-tool-metricas](../us/f2-us3-agente-analisador-e-tool-metricas.md) | Tool de consulta às métricas e agente analisador que redige o relatório. | Pronta para desenvolvimento |
| 4 | [f2-us4-agente-rag-contexto](../us/f2-us4-agente-rag-contexto.md) | Corpus sintético/público e agente de contexto com BM25. | Pronta para desenvolvimento |
| 5 | [f2-us5-agente-pesquisador-noticias](../us/f2-us5-agente-pesquisador-noticias.md) | Agente pesquisador com web search, citações e defesa contra *prompt injection*. | Pronta para desenvolvimento |
| 6 | [f2-us6-coordenador-langgraph](../us/f2-us6-coordenador-langgraph.md) | Grafo LangGraph com coordenador e os três agentes, estado tipado e limites. | Pronta para desenvolvimento |
| 7 | [f2-us7-instrumentar-langfuse](../us/f2-us7-instrumentar-langfuse.md) | Langfuse self-hosted (Compose) e instrumentação do grafo, com flag de captura de conteúdo. | Pronta para desenvolvimento |
| 8 | [f2-us8-api-relatorios](../us/f2-us8-api-relatorios.md) | `POST/GET /relatorios`, idempotência, execução em segundo plano, feature flag e auditoria. | Pronta para desenvolvimento |

## Decisões registradas
- **Usuário e escopo:** analista interno, tema livre sem entidade — menor fatia segura (sem LGPD de cliente).
- **Métricas:** tabela própria sintética — respeita fronteiras e valida *tool use* sem depender de domínios inexistentes.
- **LLM:** API da Anthropic, modelo mais capaz no coordenador e mais barato nos agentes — tool use robusto e custo baixo.
- **Notícias:** web search da Anthropic — sem integração nem fornecedor novo; citações dão rastreabilidade.
- **RAG:** corpus sintético/público + BM25 — sem infraestrutura nova; reversível via interface `recuperar`.
- **Entrega:** API assíncrona (`BackgroundTasks`) com `Idempotency-Key`; relatório em Markdown `rascunho`.
- **Orquestração LangGraph e observabilidade Langfuse self-hosted** — exigência do usuário; captura de conteúdo ligada só em dev (dados sintéticos), com flag.
- **Sem autenticação** — decisão do usuário, registrada como dívida bloqueante para uso fora de dev.

## Pendências
- [ ] (bloqueante para uso fora de dev) Autenticação e autorização por recurso.
- [ ] Validar com Compliance e DPO o envio de conteúdo a provedor externo de LLM antes de dados reais.
- [ ] Definir retenção de relatórios, execuções e traces.
- [ ] Escolha do banco de dados (decidida na US 1; sugestão: SQLite no MVP).
