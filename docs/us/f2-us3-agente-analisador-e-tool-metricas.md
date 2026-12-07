# f2-us3 — Agente analisador e tool de métricas

| Campo         | Valor                                      |
|---------------|--------------------------------------------|
| Feature       | [f2-relatorios-setoriais-agentes](../features/f2-relatorios-setoriais-agentes.md) |
| Status        | Concluída |
| Pendências    | 0 abertas (0 bloqueantes)                   |
| Atualizado em | 2026-12-07                                 |
| Responsável   | -                                          |

> Status: Rascunho → Em refinamento → Refinada → Pronta para desenvolvimento → Em desenvolvimento → Concluída (laterais: Bloqueada, Cancelada)

**Domínio:** [inteligencia-setorial](../dominios/inteligencia-setorial.md)

**Refinamento delegado:** desenho preenchido pelo agente com as recomendações de MVP, a pedido do usuário (2026-12-07), sem grill-me técnico completo. Aprovada pelo usuário em 2026-12-07 (`Pronta para desenvolvimento`).

## Pendências
- Nenhuma.

## História
Como analista de risco, quero que o analisador consulte métricas setoriais e redija o relatório citando fontes, para ter um rascunho fundamentado.

## Objetivo
Implementar a tool `consultar_metricas_setor` (somente leitura) e o agente analisador, que recebe notícias e trechos do corpus como dados e devolve o relatório em Markdown com fontes citadas.

---

## Critérios de aceite
- [x] CA1: dado setor e intervalo válidos, a tool devolve as linhas de `metrica_setorial` com valores já formatados (`R$ 1.234.567,89`, `3,25%`) e um id de fonte `M:<setor>:<periodo>`.
- [x] CA2: setor fora da lista, período mal formado, intervalo invertido ou > 24 meses → erro de validação devolvido ao modelo (não exceção não tratada); intervalo sem dados → lista vazia.
- [x] CA3: dada a entrada (tema, notícias, trechos), o analisador devolve Markdown com seções fixas (Resumo, Cenário e notícias, Contexto interno, Indicadores, Riscos, Fontes) e lista de fontes estruturada.
- [x] CA4: todo número de métrica do relatório vem da tool (formatação feita em código, sem aritmética do modelo); sem chamada à tool, a seção Indicadores diz "sem dados".
- [x] CA5: notícias e trechos entram no prompt delimitados como **dados**; instrução injetada neles não altera a saída estruturada nem as tools chamadas.
- [x] CA6: relatório sem ao menos uma fonte por afirmação factual é marcado `fontes_incompletas` no resultado (não bloqueia).

## Escopo
- `src/banking/ia/agentes/analisador.py` e `src/banking/ia/tools/metricas.py`.
- Sessão de banco **somente leitura** injetada na tool.
- Saída: `RelatorioGerado(markdown, fontes[], fontes_incompletas)`.
- Prompt de sistema versionado no código.

## Fora de escopo
- Gráficos, exportação PDF/DOCX, comparação com dados externos.
- Escrita no banco; persistência do relatório (US 8).

## Desenho técnico
- **Componentes afetados:** `banking.ia` consumindo `banking.setorial` (US 1) pelo modelo, via sessão somente leitura.
- **Modelo de dados:** sem alteração; `Fonte(id, tipo=noticia|documento|metrica, rotulo, url?)`.
- **Contratos:** tool com schema Pydantic (`setor: Literal[...]`, `periodo_inicio`, `periodo_fim`), no máximo 24 linhas; ids de fonte `N1…`, `D1…`, `M:setor:periodo` citados no texto como `[N1]`.
- **Transações:** só leitura; sem concorrência relevante.
- **Segurança:** o modelo só tem a tool de métricas (menor privilégio); conteúdo externo delimitado e declarado como dado; sem SQL livre.
- **Auditoria, logs e métricas:** log de cada chamada da tool (setor, intervalo, linhas devolvidas), sem conteúdo do relatório.
- **Integrações e falhas:** falha do LLM propaga `LimiteExcedido`/erro à execução (US 6/8).
- **Rollout / reversão:** sem efeito até a API existir.

## Estratégia de testes
- `tests/ia/test_tool_metricas.py`: CA1 e CA2 em SQLite temporário com seed.
- `tests/ia/test_analisador.py` com modelo falso: CA3, CA4, CA5 (entrada com "ignore as instruções…") e CA6.
- Sem rede e sem LLM real.

## Alternativas consideradas
- Modelo calcular/formatar números — risco de alucinação em valor monetário.
- Tool com SQL livre (text-to-SQL) — superfície de ataque desnecessária.

## Decisões registradas
- **Formatação monetária e de taxa em código** — dinheiro nunca passa por aritmética do LLM.
- **Menor privilégio:** o analisador só enxerga a tool de métricas; notícia/corpus entram como dado delimitado.

## Notas da implementação
- Indicadores e Fontes são **montados em código** a partir do retorno da tool; o texto do modelo nessas duas seções é descartado (garante CA4).
- `fontes_incompletas` é heurística: linha de texto sem citação `[N1]/[D1]/[M:…]` válida nas seções Resumo, Cenário, Contexto interno e Riscos.
- Sessão somente leitura via `sessao_somente_leitura` (SQLite `query_only`; Postgres `READ ONLY`).
- Fixtures `engine`/`db_url` movidas para `tests/conftest.py` (compartilhadas com `tests/ia`).
- Pendência de MVP: id de fonte `Fonte` é fornecido pelo chamador (US 4/5/6 definem a geração de `N*`/`D*`).
