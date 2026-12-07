# f2-us2 — Cliente LLM e limites de custo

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
Como time de desenvolvimento, quero um cliente da API da Anthropic com retries e tetos, para que os agentes chamem o LLM com custo controlado.

## Objetivo
Configurar o cliente (chave em variável de ambiente, modelo do coordenador e dos agentes), timeout/retry limitado e tetos de tokens, buscas web e passos por execução; decide os pacotes (SDK Anthropic, integração com LangGraph).
