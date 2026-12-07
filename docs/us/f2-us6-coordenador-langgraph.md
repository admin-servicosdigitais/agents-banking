# f2-us6 — Coordenador e grafo LangGraph

| Campo         | Valor                                      |
|---------------|--------------------------------------------|
| Feature       | [f2-relatorios-setoriais-agentes](../features/f2-relatorios-setoriais-agentes.md) |
| Status        | Refinada                                   |
| Pendências    | 0 abertas (0 bloqueantes)                   |
| Atualizado em | 2026-12-07                                 |
| Responsável   | -                                          |

> Status: Rascunho → Em refinamento → Refinada → Pronta para desenvolvimento → Em desenvolvimento → Concluída (laterais: Bloqueada, Cancelada)

**Domínio:** [inteligencia-setorial](../dominios/inteligencia-setorial.md)

**Refinamento delegado:** desenho preenchido pelo agente com as recomendações de MVP, a pedido do usuário (2026-12-07), sem grill-me técnico completo. Revisar antes de mover para `Pronta para desenvolvimento`.

## Pendências
- Nenhuma.

## História
Como time de desenvolvimento, quero um grafo LangGraph que orquestre os agentes, para executar o fluxo ponta a ponta de forma controlada.

## Objetivo
Implementar `executar_fluxo(tema, orcamento, callbacks)` como um grafo LangGraph: coordenador planeja, pesquisador e contexto rodam em paralelo, analisador redige.

---

## Critérios de aceite
- [ ] CA1: dado um tema e modelos falsos, `executar_fluxo` percorre `coordenador → (pesquisador ∥ contexto) → analisador` e devolve `ResultadoFluxo(relatorio, fontes, passos, tokens, buscas)`.
- [ ] CA2: o coordenador devolve um plano estruturado (setores a consultar, consultas do RAG, termos da busca de notícias) validado por Pydantic; plano inválido → 1 nova tentativa e então falha da execução.
- [ ] CA3: pesquisador e contexto executam em paralelo e seus resultados são mesclados no estado sem sobrescrita.
- [ ] CA4: falha do pesquisador **ou** do contexto não impede o relatório: a seção correspondente informa "indisponível"; falha do coordenador ou do analisador falha a execução.
- [ ] CA5: estouro de `LIMITE_PASSOS_GRAFO` (recursion limit) ou de qualquer teto do `Orcamento` termina com `LimiteExcedido`, sem chamadas adicionais.
- [ ] CA6: o grafo é um DAG sem ciclos no MVP (sem laço de revisão).

## Escopo
- Dependência: `langgraph`.
- `src/banking/ia/grafo.py` (construção e `executar_fluxo`), `src/banking/ia/estado.py` (estado tipado), `src/banking/ia/agentes/coordenador.py`.
- Configuração do `recursion_limit` a partir de `LIMITE_PASSOS_GRAFO`.

## Fora de escopo
- Laços de revisão/autocorreção, *human-in-the-loop*, checkpoints persistentes.
- Persistência do resultado e API (US 8); Langfuse (US 7).

## Desenho técnico
- **Componentes afetados:** `banking.ia` reunindo as USs 2–5.
- **Modelo de dados:** estado `FluxoState` (TypedDict/Pydantic): `tema`, `plano`, `noticias`, `trechos`, `relatorio`, `avisos[]`, com *reducers* para os campos escritos em paralelo.
- **Contratos:** `executar_fluxo(tema: str, orcamento: Orcamento, callbacks: list | None) -> ResultadoFluxo` (síncrona; a API a chama em *threadpool*).
- **Transações, idempotência e concorrência:** estado local da execução; orçamento compartilhado e *thread-safe* (US 2).
- **Segurança:** o coordenador **não** tem tools; só planeja e delega; saída dos agentes tratada como dado.
- **Auditoria, logs e métricas:** log por nó (nome, duração, tokens); `avisos` registram degradações.
- **Integrações e falhas:** política de falha parcial descrita no CA4.
- **Rollout / reversão:** sem efeito até a API existir.

## Estratégia de testes
- `tests/ia/test_grafo.py` com modelos falsos e agentes substituíveis: CA1–CA6, incluindo ordem dos nós, paralelismo, falha parcial e estouro de limites.
- Nenhuma rede.

## Alternativas consideradas
- Laço coordenador↔analisador com revisão — mais custo e complexidade; fora do MVP.
- Subagentes dinâmicos (coordenador cria agentes) — não exigido.

## Decisões registradas
- **DAG simples com fan-out paralelo** — menor fluxo que exercita coordenação, paralelismo e *reducers* do LangGraph (exigência do usuário).
- **Falha parcial degrada o relatório** em vez de abortar.
