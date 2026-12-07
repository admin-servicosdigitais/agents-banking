# f2-us8 — API de relatórios (POST/GET)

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
Como analista de risco, quero pedir um relatório por tema e consultá-lo depois, para revisar o rascunho.

## Objetivo
Expor `POST /relatorios` e `GET /relatorios/{id}` com `Idempotency-Key`, execução em segundo plano, feature flag (desligada por padrão), limite de execuções simultâneas e auditoria.
