# f1-us1 — Criar esqueleto do projeto FastAPI

| Campo         | Valor                                           |
|---------------|-------------------------------------------------|
| Feature       | [f1-hello-world](../features/f1-hello-world.md) |
| Status        | Concluída                                       |
| Pendências    | 1 aberta (0 bloqueantes)                        |
| Atualizado em | 2026-12-07                                      |
| Responsável   | -                                               |

> Status: Rascunho → Em refinamento → Refinada → Pronta para desenvolvimento → Em desenvolvimento → Concluída (laterais: Bloqueada, Cancelada)

## Pendências
- [ ] Dívida técnica (MVP): hooks de pre-commit e CI ficam para uma US futura — dono: time.

## História
Como time de desenvolvimento, quero um esqueleto de projeto Python + FastAPI com lint, tipos, testes e configuração por ambiente, para construir as funcionalidades bancárias sobre uma base verificável.

## Objetivo
Criar a estrutura do projeto Python + FastAPI (pastas, dependências, lint, tipos, testes e configuração por variáveis de ambiente), sem funcionalidade de negócio.

---

## Critérios de aceite
- [x] CA1: `uv sync` instala todas as dependências sem erro.
- [x] CA2: `uv run uvicorn banking.main:app` sobe a aplicação e `/docs` abre.
- [x] CA3: `uv run ruff check .`, `uv run mypy src` e `uv run pytest` passam.
- [x] CA4: sem variáveis definidas, valem `APP_ENV=local` e `LOG_LEVEL=INFO`.
- [x] CA5: `APP_ENV` ou `LOG_LEVEL` com valor inválido impede a aplicação de subir, com erro claro.
- [x] CA6: `.env` real não é versionado e `.env.example` não contém segredos.

## Escopo
- `pyproject.toml` e `uv.lock`, com Python 3.12 fixado, gerenciador uv.
- Dependências de runtime: `fastapi`, `uvicorn`, `pydantic-settings`.
- Dependências de desenvolvimento: `pytest`, `httpx`, `ruff`, `mypy`.
- Estrutura `src/banking/` (`__init__.py`, `main.py`, `config.py`) e `tests/`.
- Configuração: `APP_ENV` (`local`, `dev`, `prod`; padrão `local`) e `LOG_LEVEL` (`DEBUG`, `INFO`, `WARNING`, `ERROR`; padrão `INFO`).
- `.env.example` versionado; `.env` e `.venv` no `.gitignore`.
- `README` curto: instalar (`uv sync`), rodar o servidor e rodar a verificação completa (lint, tipos e testes).
- Documentação interativa `/docs` do FastAPI mantida ligada (decisão do usuário).

## Fora de escopo
- Endpoint `/hello` e log estruturado (f1-us2).
- Docker, CI, hooks de pre-commit, banco, autenticação e pastas de domínio.

## Desenho técnico
- **Componentes afetados:** novo pacote `banking` (monólito modular); nenhum domínio de negócio.
- **Modelo de dados:** não se aplica (sem persistência, sem valores monetários).
- **Contratos (API/eventos):** nenhum endpoint de negócio; apenas `/docs` e `/openapi.json` padrão do FastAPI.
- **Transações, idempotência e concorrência:** não se aplica.
- **Segurança e dados sensíveis:** nenhum segredo no código; `APP_ENV` e `LOG_LEVEL` não são segredos; `.env` fora do versionamento.
- **Auditoria, logs e métricas:** o `LOG_LEVEL` fica disponível para a f1-us2; log estruturado fora desta US.
- **Integrações e falhas:** configuração inválida falha na subida (fail fast).
- **Rollout / feature flag / reversão:** não se aplica (código novo, sem dados nem usuários).

## Estratégia de testes
- `tests/test_smoke.py`: o app FastAPI é criado.
- `tests/test_config.py`: valores padrão (CA4) e rejeição de valores inválidos (CA5).
- CA1, CA2, CA3 e CA6 são verificados pelo comando de verificação e por conferência manual.

## Alternativas consideradas
- Poetry ou pip + `requirements.txt` — uv dá lockfile reprodutível e simplicidade em uma ferramenta só.
- Pastas vazias dos 6 domínios — YAGNI; nascem quando uma US precisar.
- Sem mypy — checagem de tipos é útil desde o início em código que lidará com dinheiro.

## Decisões registradas
- **Gerenciador: uv** — lockfile e simplicidade (escolha do usuário, 2026-12-07).
- **Estrutura `src/banking/` + `tests/`, pacote único, sem camadas internas** — menor estrutura que não precisa ser desfeita; YAGNI.
- **Ruff + pytest + mypy, Python 3.12** — conjunto mínimo e consolidado.
- **`APP_ENV` + `LOG_LEVEL` via `pydantic-settings`** — pedido do usuário; padrões seguros e `.env.example`.
- **`/docs` ligado** — decisão do usuário; revisar ao existir US de deploy.
