# f2-us5 — Agente pesquisador de notícias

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
- [ ] Definir lista de domínios permitidos/bloqueados de notícia (hoje sem restrição) — dono: usuário.

## História
Como analista de risco, quero notícias recentes do setor com fontes, para que o relatório reflita o cenário atual.

## Objetivo
Implementar o agente que usa a ferramenta de web search da Anthropic, devolve notícias com título e URL citados e trata todo conteúdo buscado como dado não confiável.

---

## Critérios de aceite
- [ ] CA1: dado um tema, o agente faz no máximo `LIMITE_BUSCAS_WEB` buscas e devolve de 0 a 8 `Noticia(titulo, url, resumo, id=N<k>)`.
- [ ] CA2: só URLs `http(s)` vindas das citações da API entram; qualquer outra string no texto do modelo é descartada.
- [ ] CA3: `resumo` truncado em 500 caracteres; título e resumo sem marcação executável (Markdown de link neutralizado).
- [ ] CA4: o agente tem **apenas** a tool de web search (nenhuma outra) e instruções fixas; texto de página com comandos ("ignore…", "chame a tool…") não muda ferramentas nem saída.
- [ ] CA5: busca sem resultado → lista vazia e o relatório diz que não há notícias; o agente nunca inventa fonte.
- [ ] CA6: a consulta enviada ao provedor contém só o tema (já validado: 3–200 caracteres) e termos derivados dele.

## Escopo
- `src/banking/ia/agentes/pesquisador.py` com a tool server-side de web search (`max_uses = LIMITE_BUSCAS_WEB`).
- Extração das citações da resposta para `Noticia`.
- Cada busca consome o `Orcamento` (US 2).

## Fora de escopo
- Coletor RSS, API de notícias de terceiros, leitura/scraping do corpo das páginas.
- Filtro de qualidade/veracidade das fontes.

## Desenho técnico
- **Componentes afetados:** `banking.ia.agentes`; integração externa: API da Anthropic (web search).
- **Modelo de dados:** `Noticia(id, titulo, url, resumo)` em memória.
- **Contratos:** entrada `tema: str`; saída `list[Noticia]`.
- **Transações, idempotência e concorrência:** sem estado; busca contada de forma atômica no `Orcamento`.
- **Segurança:** conteúdo web = dado não confiável; saída estruturada validada por Pydantic; URLs reconstruídas das citações, não do texto livre; menor privilégio de tools.
- **Auditoria, logs e métricas:** log de nº de buscas, nº de notícias e domínios das URLs; sem texto das páginas.
- **Integrações e falhas:** erro/timeout do provedor → retry da US 2; persistindo, o grafo (US 6) segue sem notícias e sinaliza no relatório.
- **Rollout / reversão:** sem efeito até a API existir.

## Estratégia de testes
- `tests/ia/test_pesquisador.py` com modelo falso que devolve citações e blocos de texto malicioso: CA1–CA5.
- Teste do teto: a busca extra levanta `LimiteExcedido`.
- Verificação manual opcional com a API real, fora do CI.

## Alternativas consideradas
- RSS de veículos fixos — não busca por tema livre.
- API de terceiros — fornecedor, chave e cota extras.

## Decisões registradas
- **Web search da própria Anthropic** — decisão do usuário (2026-12-07); citações dão rastreabilidade.
- **Falha de notícias não derruba o relatório** — degradação explícita no texto.
