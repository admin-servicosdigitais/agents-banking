# f2-us4 — Agente de contexto com RAG (BM25)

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
- [ ] Conteúdo real de políticas internas só entra após validação de Compliance/DPO — dono: usuário/Compliance.

## História
Como analista de risco, quero que o relatório use políticas e normas internas, para que o parecer respeite o contexto do banco.

## Objetivo
Criar o corpus sintético/público versionado, um índice BM25 (SQLite FTS5 em memória) com `recuperar(consulta)` e o agente de contexto que formula consultas e devolve trechos com a origem.

---

## Critérios de aceite
- [ ] CA1: o corpus (`src/banking/ia/corpus/*.md`, ≥ 4 documentos sintéticos/públicos) é carregado e dividido em trechos por seção (≤ ~800 caracteres) na subida do índice.
- [ ] CA2: `recuperar("concentração de crédito no agro", k=4)` devolve até 4 trechos ordenados por relevância BM25, cada um com `documento`, `secao` e `texto`.
- [ ] CA3: consulta com sintaxe especial do FTS5 (`" * AND NEAR ( )`) não gera erro nem executa operadores (é tratada como termos); consulta vazia → lista vazia.
- [ ] CA4: busca insensível a acentos e caixa.
- [ ] CA5: o agente gera de 1 a 3 consultas a partir do tema, recupera, deduplica e devolve no máximo 8 trechos com ids de fonte `D1…`.
- [ ] CA6: nenhum documento do corpus contém dado pessoal (revisão manual registrada no PR).

## Escopo
- `src/banking/ia/rag/indice.py` (`Indice`, `Trecho`, `recuperar`), `src/banking/ia/rag/corpus_loader.py`.
- Corpus: política de crédito sintética, política de concentração setorial sintética, resumo público das normas (a partir de `docs/dominios/regulatorio-brasil.md`), glossário de risco.
- `src/banking/ia/agentes/contexto.py`.

## Fora de escopo
- Embeddings/vetores, upload de documentos, atualização do corpus em tempo de execução.
- PDFs ou fontes externas.

## Desenho técnico
- **Componentes afetados:** `banking.ia.rag`; sem tabelas persistentes (índice em `sqlite3` `:memory:` com `fts5`, reconstruído na subida).
- **Modelo de dados:** tabela virtual FTS5 `trechos(documento, secao, texto)` com `tokenize='unicode61 remove_diacritics 2'`; ordenação por `bm25()`.
- **Contratos:** `recuperar(consulta: str, k: int = 4) -> list[Trecho]`, interface estável para trocar por vetores no futuro.
- **Transações, idempotência e concorrência:** índice somente leitura após a carga (seguro entre threads com conexão por thread/`check_same_thread=False` + só leitura).
- **Segurança:** consulta sanitizada (tokens alfanuméricos entre aspas), sem montagem de SQL por concatenação; corpus sem dado pessoal.
- **Auditoria, logs e métricas:** log da quantidade de trechos e dos documentos de origem por consulta; sem texto.
- **Integrações e falhas:** FTS5 ausente no SQLite local → falha clara na subida do índice.
- **Rollout / reversão:** sem efeito até a API existir.

## Estratégia de testes
- `tests/ia/test_indice.py`: CA1–CA4 com um corpus de teste pequeno.
- `tests/ia/test_agente_contexto.py` com modelo falso: CA5.
- Teste que varre o corpus em busca de padrões de CPF/CNPJ/e-mail (CA6, apoio).

## Alternativas consideradas
- `rank-bm25` — nova dependência para algo que o SQLite já faz.
- Vetorial (embeddings) — infra e fornecedor extras sem necessidade comprovada.

## Decisões registradas
- **BM25 via FTS5 em memória** — zero dependência nova; corpus pequeno; reversível pela interface `recuperar`.
- **Corpus sintético/público versionado** — decisão do usuário (2026-12-07).
