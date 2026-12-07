# f2-us7 — Instrumentar o fluxo com Langfuse

| Campo         | Valor                                                                 |
|---------------|-----------------------------------------------------------------------|
| Feature       | [f2-relatorios-setoriais-agentes](../features/f2-relatorios-setoriais-agentes.md) |
| Status        | Rascunho                                                              |
| Pendências    | 0 abertas (0 bloqueantes)                                             |
| Atualizado em | 2026-12-07                                                            |
| Responsável   | -                                                                     |

> Status: Rascunho → Em refinamento → Refinada → Pronta para desenvolvimento → Em desenvolvimento → Concluída (laterais: Bloqueada, Cancelada)

**Domínio:** [inteligencia-setorial](../dominios/inteligencia-setorial.md)

## Pendências
- Nenhuma (refinamento pendente).

## História
Como time de desenvolvimento, quero traces dos agentes no Langfuse, para depurar e auditar as execuções.

## Objetivo
Subir o Langfuse self-hosted via Docker Compose, instrumentar o grafo, correlacionar `trace_id` com `X-Request-ID`, flag `LANGFUSE_CAPTURE_CONTENT` e degradar sem derrubar a execução.
