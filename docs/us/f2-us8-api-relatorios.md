# f2-us8 — API de relatórios (POST/GET)

| Campo         | Valor                                      |
|---------------|--------------------------------------------|
| Feature       | [f2-relatorios-setoriais-agentes](../features/f2-relatorios-setoriais-agentes.md) |
| Status        | Concluída |
| Pendências    | 3 abertas (0 bloqueantes)                   |
| Atualizado em | 2026-12-07                                 |
| Responsável   | -                                          |

> Status: Rascunho → Em refinamento → Refinada → Pronta para desenvolvimento → Em desenvolvimento → Concluída (laterais: Bloqueada, Cancelada)

**Domínio:** [inteligencia-setorial](../dominios/inteligencia-setorial.md)

**Refinamento delegado:** desenho preenchido pelo agente com as recomendações de MVP, a pedido do usuário (2026-12-07), sem grill-me técnico completo. Aprovada pelo usuário em 2026-12-07 (`Pronta para desenvolvimento`).

## Pendências
- [x] Implementada em 2026-12-07; `tokens_entrada`/`tokens_saida` simplificados para `tokens` (total), pois o orçamento não separa. Teste manual ponta a ponta com API real/Langfuse ainda não executado (requer `ANTHROPIC_API_KEY`).
- [ ] Autenticação e autorização por recurso dispensadas por decisão do usuário (exceção ao `AGENTS.md`, seção 1): **impede uso fora de dev (não bloqueia o desenvolvimento)**; dívida técnica até existir `identidade-acesso` — dono: usuário.
- [ ] Definir retenção dos relatórios e execuções — dono: usuário/Compliance.
- [ ] Validar com Compliance/DPO o envio de conteúdo ao provedor de LLM antes de dados reais — dono: usuário/Compliance.

## História
Como analista de risco, quero pedir um relatório por tema e consultá-lo depois, para revisar o rascunho.

## Objetivo
Expor `POST /relatorios` e `GET /relatorios/{id}` com `Idempotency-Key`, execução em segundo plano, feature flag (desligada por padrão), limite de execuções simultâneas e auditoria.

---

## Critérios de aceite
- [ ] CA1: `POST /relatorios` com `{"tema": "..."}` (3–200 caracteres) e `Idempotency-Key` → `202` com `execucao_id`, `estado=em_andamento` e `Location: /relatorios/{id}`.
- [ ] CA2: mesma chave e mesmo tema → devolve a execução existente (sem nova execução nem custo); mesma chave com tema diferente → `409`.
- [ ] CA3: sem `Idempotency-Key` ou com formato inválido, ou tema fora do tamanho → `422`.
- [ ] CA4: `GET /relatorios/{id}` → `200` com `estado` (`em_andamento|concluido|falhou`), `motivo_falha` (se houver) e, quando concluído, `relatorio` (`conteudo_markdown`, `fontes[]`, `status="rascunho"`) e totais de tokens/buscas; id inexistente → `404`.
- [ ] CA5: `RELATORIOS_HABILITADO=false` (padrão) → as rotas respondem `404` (não são registradas).
- [ ] CA6: acima de `RELATORIOS_MAX_CONCORRENTES` (padrão 2) execuções em andamento → `429` com `Retry-After`.
- [ ] CA7: falha do fluxo (incl. `limite_excedido`) → execução `falhou` com `motivo_falha` curto, sem vazar detalhes internos; nenhum relatório é gravado.
- [ ] CA8: na subida, execuções `em_andamento` órfãs viram `falhou` com motivo `interrompida`.
- [ ] CA9: cada execução gera logs `execucao_iniciada|concluida|falhou` com `execucao_id`, `request_id`, `trace_id`, duração e totais — sem conteúdo do tema nem do relatório.

## Escopo
- Tabelas `execucao` e `relatorio` (migração Alembic) e módulo `src/banking/relatorios/` (rotas, serviço, repositório).
- Execução em segundo plano com `BackgroundTasks` chamando `executar_fluxo` (US 6) em *threadpool*, com callbacks do Langfuse (US 7).
- Configuração: `RELATORIOS_HABILITADO=false`, `RELATORIOS_MAX_CONCORRENTES=2`.
- Atualizar `README`, `.env.example` e o documento do domínio.

## Fora de escopo
- Autenticação, autorização, propriedade por usuário.
- Listagem, edição, aprovação/publicação, exclusão e exportação de relatórios.
- Fila de jobs, streaming de progresso, cancelamento.

## Desenho técnico
- **Componentes afetados:** novo `banking.relatorios` usando `banking.ia` e `banking.db`.
- **Modelo de dados:**
  - `execucao`: `id` (UUID4, PK), `chave_idempotencia` (`UNIQUE`), `tema`, `estado` (`CHECK`), `motivo_falha`, `tokens` (total; o `Orcamento` da US 2 só acumula o total), `buscas_web` (inteiros), `trace_id`, `request_id`, `criado_em`, `concluido_em` (UTC).
  - `relatorio`: `id` (UUID4), `execucao_id` (FK `UNIQUE`), `conteudo_markdown`, `fontes_json`, `status` (`CHECK = 'rascunho'`), `criado_em`.
  - Nenhum valor monetário; a moeda dos números está no texto formatado do relatório.
- **Contratos:** `POST /relatorios` (`Idempotency-Key`: 1–64 caracteres `[A-Za-z0-9_-]`) e `GET /relatorios/{id}`; erros em JSON `{"erro": "<codigo>", "mensagem": "..."}` (`validacao`, `conflito_idempotencia`, `nao_encontrado`, `limite_concorrencia`). Sem versionamento no caminho no MVP.
- **Transações, idempotência e concorrência:** criação da `execucao` em uma transação protegida pela `UNIQUE` da chave (corrida resolvida relendo a existente); relatório e estado `concluido` gravados na **mesma transação**; limite de simultâneas por contador/semáforo em memória (processo único no MVP).
- **Segurança e dados sensíveis:** sem autenticação (dívida bloqueante fora de dev); feature desligada por padrão; tema validado e só tamanho limitado; nada de dado pessoal por regra do domínio; erros sem *stack trace*; `/docs` herda a decisão da f1.
- **Auditoria, logs e métricas:** CA9; a tabela `execucao` é a trilha (quem/quando/custo, sem identidade de usuário por ora).
- **Integrações e falhas:** Anthropic e Langfuse conforme US 2/5/7; falhas viram `falhou` com motivo curto.
- **Rollout / reversão:** flag desligada por padrão; `alembic downgrade` remove as tabelas.

## Estratégia de testes
- `tests/relatorios/test_api.py` com `TestClient` e `executar_fluxo` substituído por um falso: CA1–CA7 e CA9.
- `tests/relatorios/test_concorrencia.py`: requisições simultâneas com a mesma chave criam uma só execução; CA6.
- `tests/relatorios/test_recuperacao.py`: CA8.
- Teste manual ponta a ponta com a API real e o Langfuse local (fora do CI), validando o critério de sucesso da feature (< 2 min, 3 tipos de fonte).

## Alternativas consideradas
- Resposta síncrona — estoura timeouts.
- Celery/Redis — infraestrutura sem necessidade comprovada no MVP.
- `PUT` com chave na URL como idempotência — o cabeçalho `Idempotency-Key` é o padrão de mercado em APIs financeiras.

## Decisões registradas
- **`BackgroundTasks` + processo único** — menor solução que atende; a recuperação de órfãs (CA8) cobre reinício.
- **`UNIQUE` na chave de idempotência** — o banco decide a corrida, não o código.
- **Relatório sempre `rascunho`, com `CHECK`** — reforça a revisão humana.
- **Sem autenticação** — decisão do usuário, registrada como pendência bloqueante fora de dev.
