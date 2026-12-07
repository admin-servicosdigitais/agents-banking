# Langfuse local (f2-us7)

Observabilidade dos agentes de IA, **self-hosted, só para desenvolvimento** (dados não saem da máquina; portas em `127.0.0.1`).

## Subir
```bash
cp deploy/langfuse/.env.example deploy/langfuse/.env   # troque todos os segredos
docker compose --env-file deploy/langfuse/.env -f deploy/langfuse/docker-compose.yml up -d
```
UI em http://localhost:3000 (usuário/senha de `LANGFUSE_INIT_*`).

## Ligar na aplicação (`.env` da raiz)
```
LANGFUSE_ENABLED=true
LANGFUSE_HOST=http://localhost:3000
LANGFUSE_PUBLIC_KEY=<mesmo de deploy/langfuse/.env>
LANGFUSE_SECRET_KEY=<idem>
LANGFUSE_CAPTURE_CONTENT=false
```
- `LANGFUSE_CAPTURE_CONTENT=false` (padrão): prompts/respostas/saídas de tools viram `[omitido]`; só modelo, tokens, latência e nome do nó. Ligue só em dev, com dados sintéticos. Com `APP_ENV=prod` a aplicação não sobe com `true`.
- Falha do Langfuse nunca derruba a execução (log `warning`).
- O `trace_id` é derivado do `X-Request-ID` (`langfuse_trace` nos logs).

## Versão
Servidor fixado em `3.227.1` (v3 aceita ingestão OpenTelemetry usada pelo SDK `langfuse` 5.x). Revisar ao atualizar.

## Retenção
Pendente de definição (usuário/Compliance): por ora os traces ficam nos volumes Docker até `docker compose down -v`.
