# f2-us2 — Cliente LLM e limites de custo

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
- [x] Confirmar os IDs de modelo e o tipo da tool de web search na documentação vigente da Anthropic ao implementar — dono: time. **Decisão:** IDs `claude-sonnet-5-5`/`claude-haiku-5-5` confirmados no ambiente de desenvolvimento; a tool de web search fica para a US 5.
- Nota de implementação: tokens só são conhecidos após a resposta; o estouro é detectado pelo callback na **chamada seguinte** (CA3). `llm_max_retries` limitado a ≤ 2.

## História
Como time de desenvolvimento, quero um cliente da API da Anthropic com retries e tetos, para que os agentes chamem o LLM com custo controlado.

## Objetivo
Configurar os modelos do coordenador e dos agentes (`langchain-anthropic`), com timeout, retry limitado e um **orçamento por execução** (tokens, buscas web e passos) que interrompe a execução ao estourar.

---

## Critérios de aceite
- [x] CA1: dado `ANTHROPIC_API_KEY` ausente, a aplicação **sobe** (feature desligada) mas qualquer fábrica de LLM falha com erro claro; a chave nunca aparece em log, `repr` ou erro.
- [x] CA2: `build_llm(papel)` devolve o modelo configurado para `coordenador` (padrão `claude-sonnet-5-5`) ou `agente` (padrão `claude-haiku-5-5`), com timeout e no máximo 2 retries.
- [x] CA3: dado um `Orcamento` com teto de tokens, quando o consumo acumulado o ultrapassa, então a próxima chamada levanta `LimiteExcedido("tokens")`; idem para buscas web e passos.
- [x] CA4: o consumo de tokens (entrada e saída) de cada resposta é somado ao orçamento da execução.
- [x] CA5: valores de configuração inválidos (teto ≤ 0, modelo vazio) impedem a subida.

## Escopo
- Dependências: `langchain-anthropic` (traz o SDK `anthropic`).
- `src/banking/ia/llm.py` (`build_llm`) e `src/banking/ia/orcamento.py` (`Orcamento`, `LimiteExcedido`).
- Configuração: `ANTHROPIC_API_KEY` (`SecretStr`, opcional), `LLM_MODEL_COORDENADOR`, `LLM_MODEL_AGENTE`, `LLM_TIMEOUT_S=60`, `LLM_MAX_RETRIES=2`, `LIMITE_TOKENS_EXECUCAO=50000`, `LIMITE_BUSCAS_WEB=5`, `LIMITE_PASSOS_GRAFO=20`.
- Callback do LangChain que alimenta o `Orcamento` com `usage_metadata`.

## Fora de escopo
- Outros provedores ou abstração de provedor (YAGNI).
- Cache de respostas, fila, custo em reais.
- Uso real da API em testes automatizados.

## Desenho técnico
- **Componentes afetados:** novo pacote `banking.ia` (infra do domínio inteligencia-setorial).
- **Modelo de dados:** nenhum (o orçamento é em memória, por execução; a persistência dos totais é da US 8).
- **Contratos:** `build_llm(papel, orcamento) -> BaseChatModel`; `Orcamento.consumir_tokens(n)`, `.consumir_busca()`, `.consumir_passo()` levantam `LimiteExcedido`.
- **Transações, idempotência e concorrência:** `Orcamento` com `threading.Lock` (nós paralelos do grafo na US 6 o compartilham).
- **Segurança:** chave só em ambiente, `SecretStr`; nunca logada; prompts não vão para o log de aplicação.
- **Auditoria, logs e métricas:** log estruturado por chamada com papel, modelo, tokens e latência (sem conteúdo).
- **Integrações e falhas:** timeout 60 s, até 2 retries com *backoff* só para erros transitórios (429/5xx); depois falha a execução.
- **Rollout / reversão:** sem efeito até a US 8 expor a API.

## Estratégia de testes
- `tests/ia/test_orcamento.py`: CA3 e CA4 com tetos baixos e concorrência (várias threads).
- `tests/ia/test_llm.py`: CA1 (sem chave, sem vazamento no `repr`), CA2 e CA5 sem rede.
- Todos os testes de agentes usarão modelos falsos do LangChain; nenhuma chamada real.

## Alternativas consideradas
- SDK `anthropic` direto — LangGraph e Langfuse integram melhor via LangChain.
- Teto só por tokens — busca web tem custo próprio e precisa de teto separado.

## Decisões registradas
- **`langchain-anthropic`, coordenador em `claude-sonnet-5-5` e agentes em `claude-haiku-5-5`** — equilíbrio capacidade/custo (recomendação do agente; ajustável por configuração).
- **Orçamento por execução com três tetos** — controle de custo exigido pela ausência de autenticação.
