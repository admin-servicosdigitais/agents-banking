# f1-us2 — Expor endpoint GET /hello

| Campo         | Valor                                           |
|---------------|-------------------------------------------------|
| Feature       | [f1-hello-world](../features/f1-hello-world.md) |
| Status        | Refinada                                        |
| Pendências    | 0 abertas (0 bloqueantes)                       |
| Atualizado em | 2026-12-07                                      |
| Responsável   | -                                               |

> Status: Rascunho → Em refinamento → Refinada → Pronta para desenvolvimento → Em desenvolvimento → Concluída (laterais: Bloqueada, Cancelada)

## Pendências
- Nenhuma.

## História
Como time de desenvolvimento, quero um endpoint `GET /hello` com log estruturado e correlação de requisições, para provar o serviço de ponta a ponta e validar a observabilidade mínima.

## Objetivo
Expor `GET /hello` respondendo `200` com `{"message": "hello world"}`, com teste automatizado e log estruturado com ID de correlação.

---

## Critérios de aceite
- [ ] CA1: `GET /hello` retorna `200` e `{"message": "hello world"}`.
- [ ] CA2: sem `X-Request-ID` na requisição, a resposta traz um `X-Request-ID` gerado (UUID).
- [ ] CA3: com um `X-Request-ID` válido, a resposta devolve o mesmo valor.
- [ ] CA4: com um `X-Request-ID` inválido (caracteres fora de alfanumérico/hífen ou mais de 64), o valor é descartado e um novo é gerado.
- [ ] CA5: cada requisição gera uma linha de log JSON com `request_id`, `method`, `path`, `status`, `duration_ms` e `app_env`.
- [ ] CA6: o log não contém corpo, cabeçalhos nem IP.
- [ ] CA7: `POST /hello` → `405` e caminho inexistente → `404`; ambas as respostas também levam `X-Request-ID`.
- [ ] CA8: `ruff`, `mypy` e `pytest` continuam passando.

## Escopo
- Endpoint `GET /hello` público, sem autenticação (`src/banking/hello.py`, registrado em `main.py`).
- Dependência de runtime nova: `structlog`.
- Configuração do structlog com saída JSON, `LOG_LEVEL` e `app_env` em cada linha (`src/banking/logging.py`).
- Middleware de correlação (`src/banking/middleware.py`): aceita `X-Request-ID` válido (até 64 caracteres alfanuméricos ou hífen) ou gera UUID; coloca o ID em `contextvars` do structlog; devolve o cabeçalho na resposta; registra uma linha ao final da requisição.

## Fora de escopo
- Autenticação, health e readiness, métricas, tracing distribuído, versionamento de API e outros endpoints.

## Desenho técnico
- **Componentes afetados:** pacote `banking` (`hello`, `logging`, `middleware`, `main`); nenhum domínio de negócio.
- **Modelo de dados:** não se aplica.
- **Contratos (API/eventos):** `GET /hello` → `200` `{"message": "hello world"}`. Cabeçalho `X-Request-ID` aceito na requisição e devolvido na resposta. `405` e `404` padrão do FastAPI.
- **Transações, idempotência e concorrência:** não se aplica; o contexto de log usa `contextvars`, isolado por requisição.
- **Segurança e dados sensíveis:** endpoint público sem dados sensíveis; `X-Request-ID` recebido é validado para evitar injeção em log; o log não registra corpo, cabeçalhos nem IP (LGPD, minimização).
- **Auditoria, logs e métricas:** uma linha JSON por requisição com `request_id`, `method`, `path`, `status`, `duration_ms` e `app_env`; nível por `LOG_LEVEL`. Sem métricas nesta US.
- **Integrações e falhas:** nenhuma integração externa.
- **Rollout / feature flag / reversão:** não se aplica (código novo, sem dados nem usuários); reversão por `git revert`.

## Estratégia de testes
Com `TestClient` do FastAPI e `capture_logs` do structlog:
- `tests/test_hello.py`: CA1 e CA7.
- `tests/test_correlation.py`: CA2, CA3 e CA4.
- `tests/test_request_log.py`: CA5 e CA6.
- CA8 pelo comando de verificação completo.

## Alternativas consideradas
- Formatter JSON próprio sobre o `logging` padrão — sem dependência nova, mas exigiria escrever à mão o contexto de correlação.
- `python-json-logger` — só formata o `logging` padrão e não resolve o contexto de correlação.

## Decisões registradas
- **structlog** — escolha do usuário (2026-12-07); `contextvars` nativo para o `request_id`. Custo: uma dependência a mais.
- **`X-Request-ID` validado (até 64 caracteres alfanuméricos ou hífen)** — evita injeção em log; ID inválido é substituído por UUID.
- **Log sem corpo, cabeçalhos nem IP** — minimização de dados pessoais (LGPD).
