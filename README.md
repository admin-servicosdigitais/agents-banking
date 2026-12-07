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

Valor inválido impede a aplicação de subir.

## Verificar (lint, tipos e testes)
```bash
uv run ruff check . && uv run mypy src && uv run pytest
```
