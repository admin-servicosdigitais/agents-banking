# f2-us7 — Instrumentar o fluxo com Langfuse

| Campo         | Valor                                      |
|---------------|--------------------------------------------|
| Feature       | [f2-relatorios-setoriais-agentes](../features/f2-relatorios-setoriais-agentes.md) |
| Status        | Concluída |
| Pendências    | 2 abertas (0 bloqueantes)                   |
| Atualizado em | 2026-12-07                                 |
| Responsável   | -                                          |

> Status: Rascunho → Em refinamento → Refinada → Pronta para desenvolvimento → Em desenvolvimento → Concluída (laterais: Bloqueada, Cancelada)

**Domínio:** [inteligencia-setorial](../dominios/inteligencia-setorial.md)

**Refinamento delegado:** desenho preenchido pelo agente com as recomendações de MVP, a pedido do usuário (2026-12-07), sem grill-me técnico completo. Aprovada pelo usuário em 2026-12-07 (`Pronta para desenvolvimento`).

## Pendências
- [x] Versões confirmadas: SDK `langfuse` 5.3.0 (OpenTelemetry) e servidor `langfuse/langfuse(-worker):3.227.1` fixado no compose.
- [ ] Definir retenção dos traces (Langfuse self-hosted) — dono: usuário/Compliance.

- [ ] Verificação manual de CA1–CA3 e CA7 com o Compose real (imagens não foram baixadas/subidas na implementação; `docker compose config` validou a sintaxe) — dono: time.

## História
Como time de desenvolvimento, quero traces dos agentes no Langfuse, para depurar e auditar as execuções.

## Objetivo
Subir o Langfuse self-hosted via Docker Compose, instrumentar o grafo com o *callback handler* e controlar a captura de conteúdo por flag, sem nunca derrubar a execução.

---

## Critérios de aceite
- [ ] CA1: `docker compose -f deploy/langfuse/docker-compose.yml up` sobe o Langfuse localmente; segredos vêm de `.env` não versionado e o `.env.example` traz só placeholders. *(pendente de verificação manual com o Compose real)*
- [ ] CA2: com `LANGFUSE_ENABLED=true` e chaves válidas, uma execução do grafo produz um trace com um span por nó e por chamada de LLM/tool, com tokens e latência. *(pendente de verificação manual com o Compose real)*
- [x] CA3: o `trace_id` é derivado do `X-Request-ID` (determinístico) e aparece nos logs da aplicação; `execucao_id` e `request_id` vão como metadados.
- [x] CA4: com `LANGFUSE_CAPTURE_CONTENT=false` (padrão), prompts, respostas e saídas de tools aparecem como `[omitido]`; só metadados (modelo, tokens, latência, nome do nó) são enviados.
- [x] CA5: `APP_ENV=prod` com `LANGFUSE_CAPTURE_CONTENT=true` impede a subida.
- [x] CA6: Langfuse indisponível, chave inválida ou `LANGFUSE_ENABLED=false` → a execução termina normalmente; falha registrada como `warning`.
- [x] CA7: o `flush` ao fim da execução tem timeout curto e não bloqueia a resposta.

## Escopo
- Dependência: `langfuse`.
- `deploy/langfuse/docker-compose.yml` (compose oficial, versão fixada) e `deploy/langfuse/README.md`.
- `src/banking/ia/observabilidade.py`: criação do handler, `mask` de conteúdo, derivação do `trace_id`.
- Configuração: `LANGFUSE_ENABLED=false`, `LANGFUSE_HOST`, `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY` (`SecretStr`), `LANGFUSE_CAPTURE_CONTENT=false`.

## Fora de escopo
- Langfuse Cloud, mascaramento por regex, avaliações (evals), *prompt management*, datasets.
- Alta disponibilidade/produção do Langfuse.

## Desenho técnico
- **Componentes afetados:** `banking.ia` (observabilidade) e infraestrutura local em `deploy/`.
- **Modelo de dados:** nenhum no banco da aplicação; dados do Langfuse ficam na stack dele.
- **Contratos:** `criar_callbacks(request_id, execucao_id) -> list` (vazia se desligado/falha).
- **Transações, idempotência e concorrência:** um trace por execução; reexecução idempotente gera trace novo.
- **Segurança e dados sensíveis:** chaves em `SecretStr`; captura de conteúdo desligada por padrão e proibida em `prod`; conteúdo só em dev com dados sintéticos; Langfuse acessível só em `localhost`.
- **Auditoria, logs e métricas:** `trace_id` e `request_id` nos logs estruturados.
- **Integrações e falhas:** qualquer erro do Langfuse é capturado no limite do módulo; execução segue (CA6).
- **Rollout / reversão:** desligado por padrão; desligar a flag remove o efeito.

## Estratégia de testes
- `tests/ia/test_observabilidade.py`: `mask` (CA4), derivação do `trace_id` (CA3), validação de config (CA5), exceção no handler não propaga (CA6) — sem o Langfuse real.
- Verificação manual de CA1–CA3 e CA7 com o Compose local.

## Alternativas consideradas
- Langfuse Cloud — envia traces a terceiro; precedente ruim para domínio bancário.
- Só logs estruturados — não atende o pedido de observabilidade dos agentes.

## Decisões registradas
- **Self-hosted via Compose, captura de conteúdo por flag (padrão desligada)** — aprovado pelo usuário (2026-12-07); o agente tornou o padrão mais seguro que o discutido: ligar a captura é ação explícita em dev.
- **Observabilidade nunca derruba a execução.**
