# Banking (MVP)

Python 3.12 + FastAPI, gerenciado com [uv](https://docs.astral.sh/uv/).

## Instalar
```bash
uv sync
cp .env.example .env   # opcional; sem ele valem os padrões
```

## Rodar
```bash
uv run uvicorn banking.main:app --reload
```
Documentação interativa em http://localhost:8000/docs

## Configuração
| Variável | Valores | Padrão |
|---|---|---|
| `APP_ENV` | `local`, `dev`, `prod` | `local` |
| `LOG_LEVEL` | `DEBUG`, `INFO`, `WARNING`, `ERROR` | `INFO` |

Valor inválido impede a aplicação de subir.

## Verificar (lint, tipos e testes)
```bash
uv run ruff check . && uv run mypy src && uv run pytest
```
