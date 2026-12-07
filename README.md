# Banking (MVP)

Python 3.12 + FastAPI, gerenciado com [uv](https://docs.astral.sh/uv/).

## Instalar
```bash
uv sync
cp .env.example .env   # opcional; sem ele valem os padrões
```

## Rodar
```bash
uv run python -m banking
```
Sobe em `0.0.0.0:8000` (acessível pela rede local) com reload quando `APP_ENV=local`.
Documentação interativa em http://localhost:8000/docs (ou `http://<ip-do-servidor>:8000/docs`).

## Configuração
| Variável | Valores | Padrão |
|---|---|---|
| `APP_ENV` | `local`, `dev`, `prod` | `local` |
| `APP_HOST` | endereço de escuta (`127.0.0.1` = só local) | `0.0.0.0` |
| `APP_PORT` | porta | `8000` |
| `LOG_LEVEL` | `DEBUG`, `INFO`, `WARNING`, `ERROR` | `INFO` |

| `RELATORIOS_HABILITADO` | `true`/`false` — liga a API de relatórios (f2-us8) | `false` |
| `RELATORIOS_MAX_CONCORRENTES` | execuções simultâneas (acima → `429`) | `2` |

Valor inválido impede a aplicação de subir.

## API de relatórios (f2-us8)
Desligada por padrão (`RELATORIOS_HABILITADO=false` → rotas `404`). **Sem autenticação: use só em dev.**
Requer `ANTHROPIC_API_KEY` e `alembic upgrade head`.
```bash
curl -i -X POST localhost:8000/relatorios -H 'Idempotency-Key: abc-1' \
  -H 'Content-Type: application/json' -d '{"tema": "risco no agronegócio"}'   # 202 + Location
curl localhost:8000/relatorios/<execucao_id>   # em_andamento | concluido | falhou
```
Execuções que estavam em andamento ao reiniciar viram `falhou` (`interrompida`).

## Verificar (lint, tipos e testes)
```bash
uv run ruff check . && uv run mypy src && uv run pytest
```
