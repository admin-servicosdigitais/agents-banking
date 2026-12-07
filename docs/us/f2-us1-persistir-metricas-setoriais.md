# f2-us1 — Persistir métricas setoriais com seed sintético

| Campo         | Valor                                      |
|---------------|--------------------------------------------|
| Feature       | [f2-relatorios-setoriais-agentes](../features/f2-relatorios-setoriais-agentes.md) |
| Status        | Refinada                                   |
| Pendências    | 1 abertas (0 bloqueantes)                   |
| Atualizado em | 2026-12-07                                 |
| Responsável   | -                                          |

> Status: Rascunho → Em refinamento → Refinada → Pronta para desenvolvimento → Em desenvolvimento → Concluída (laterais: Bloqueada, Cancelada)

**Domínio:** [inteligencia-setorial](../dominios/inteligencia-setorial.md)

**Refinamento delegado:** desenho preenchido pelo agente com as recomendações de MVP, a pedido do usuário (2026-12-07), sem grill-me técnico completo. Revisar antes de mover para `Pronta para desenvolvimento`.

## Pendências
- [ ] Compliance/DPO validar o uso futuro de métricas reais (hoje só sintéticas) — dono: usuário/Compliance.

## História
Como time de desenvolvimento, quero persistência e uma tabela de métricas setoriais agregadas, para que o agente analisador consulte dados.

## Objetivo
Adicionar o banco (SQLite via SQLAlchemy 2.x + Alembic), a tabela `metrica_setorial` com constraints e um seed sintético determinístico, sem dado pessoal.

---

## Critérios de aceite
- [ ] CA1: `uv run alembic upgrade head` cria a tabela `metrica_setorial` num banco vazio; `alembic downgrade base` a remove.
- [ ] CA2: dado o banco migrado, quando se insere linha com `inadimplencia_bps` fora de 0–10000, `qtd_clientes` < 5, valor negativo ou `periodo` fora do formato `AAAA-MM`, então o banco rejeita (constraint `CHECK`).
- [ ] CA3: dado (`setor`, `periodo`) já existente, quando se insere de novo, então o banco rejeita (`UNIQUE`).
- [ ] CA4: `uv run python -m banking.seed` insere 72 linhas (6 setores × 12 meses de 2025); rodar de novo não duplica nem altera (idempotente) e o conteúdo é idêntico entre execuções (determinístico).
- [ ] CA5: sem `DATABASE_URL`, vale `sqlite:///./data/banking.db`; URL inválida impede a subida com erro claro.
- [ ] CA6: o seed nunca roda automaticamente na subida da aplicação.
- [ ] CA7: nenhum campo usa ponto flutuante; dinheiro em centavos (inteiro) e taxa em pontos-base (inteiro).

## Escopo
- Dependências: `sqlalchemy>=2`, `alembic`.
- `src/banking/db.py`: engine, fábrica de sessão e `PRAGMA foreign_keys=ON` em toda conexão.
- `src/banking/setorial/models.py` (modelo declarativo) e `src/banking/setorial/seed.py` (`python -m banking.seed`).
- `alembic.ini` + `migrations/` com a migração inicial.
- `DATABASE_URL` em `Settings` e `.env.example`; `data/` no `.gitignore`.

## Fora de escopo
- Repositório de leitura/escrita genérico, ORM de relacionamentos e outras tabelas (execução e relatório ficam na US 8).
- Dados reais; qualquer coluna de moeda; setores configuráveis por API.

## Desenho técnico
- **Componentes afetados:** novo módulo `banking.db` e pacote `banking.setorial` (dados do domínio inteligencia-setorial); nenhum outro domínio.
- **Modelo de dados:** tabela `metrica_setorial`
  | Coluna | Tipo | Regra |
  |---|---|---|
  | `id` | inteiro PK | autoincremento |
  | `setor` | texto | obrigatório, slug minúsculo (`agro`, `varejo`, `industria`, `servicos`, `construcao`, `energia`) |
  | `periodo` | texto `AAAA-MM` | `CHECK` de formato |
  | `qtd_clientes` | inteiro | `CHECK (>= 5)` — piso de agregação contra reidentificação |
  | `exposicao_total_centavos` | inteiro | `CHECK (>= 0)` |
  | `inadimplencia_bps` | inteiro | `CHECK (BETWEEN 0 AND 10000)` |
  `UNIQUE (setor, periodo)` (cria também o índice de consulta). Moeda BRL implícita (nome da coluna); sem coluna `moeda` (YAGNI).
- **Contratos:** nenhum endpoint; contrato interno é o modelo, consumido pela tool da US 3.
- **Transações, idempotência e concorrência:** seed em uma transação, com `INSERT … ON CONFLICT DO NOTHING`; leitura sem lock. SQLite com `PRAGMA foreign_keys=ON`.
- **Segurança e dados sensíveis:** só agregados sintéticos; arquivo `.db` fora do git; sem segredo.
- **Auditoria, logs e métricas:** o seed registra um log estruturado com a quantidade inserida/ignorada.
- **Integrações e falhas:** URL de banco inválida falha na subida (*fail fast*).
- **Rollout / reversão:** `alembic downgrade`; o seed é opcional e reexecutável.
- **Seed:** gerador determinístico (`random.Random(42)`) com sazonalidade no agro e inadimplência crescente em construção, para o analisador ter o que comentar.

## Estratégia de testes
- `tests/setorial/test_constraints.py`: CA2 e CA3 num SQLite temporário com a migração aplicada.
- `tests/setorial/test_seed.py`: CA4 (72 linhas, idempotente, determinístico) e CA7.
- `tests/test_config.py`: CA5.
- CA1 e CA6 por conferência do comando e por teste de que `create_app()` não popula o banco.

## Alternativas consideradas
- `sqlite3` puro sem migrações — esquema difícil de evoluir; Alembic será necessário na US 8.
- SQLModel — camada extra sobre SQLAlchemy, menos maduro.
- Postgres já no MVP — operação extra sem necessidade; a troca é só a URL.

## Decisões registradas
- **SQLAlchemy 2 + Alembic + SQLite** — padrão consolidado em FastAPI, migrações reversíveis (aprovado pelo usuário, 2026-12-07).
- **Piso de 5 clientes por agregado, seed de 72 linhas (6 setores × 12 meses)** — recomendação do agente; menor tabela que sustenta tendência e comparação.
- **Seed por comando explícito, nunca na subida** — evita efeito colateral implícito.
