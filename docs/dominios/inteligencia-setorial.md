# Inteligência Setorial

| Campo         | Valor      |
|---------------|------------|
| Tipo          | Suporte    |
| Status        | Rascunho   |
| Dono          | -          |
| Atualizado em | 2026-12-07 |

## Propósito
Apoiar o analista interno de risco/crédito com **relatórios de panorama setorial** gerados por um fluxo de agentes de IA (coordenador, pesquisador de notícias, contexto via RAG e analisador de dados). O resultado é sempre um **rascunho** para revisão humana; o domínio **não decide nada** sobre clientes, crédito ou dinheiro.

## Linguagem ubíqua
| Termo | Definição |
|---|---|
| Relatório | Documento Markdown em `rascunho`, gerado a partir de um tema livre, com fontes citadas. |
| Execução | Uma rodada do fluxo de agentes para um tema; tem estado, limites de custo e log. |
| Agente | Nó do grafo com um papel: coordenador, pesquisador de notícias, contexto (RAG) ou analisador. |
| Métrica setorial | Dado **agregado** por setor e período (sem identificar pessoa ou cliente). |
| Corpus | Conjunto de documentos sintéticos/públicos versionados no repositório, indexados para o RAG. |
| Trecho (*chunk*) | Fragmento do corpus devolvido pela busca, com o documento de origem. |
| Ferramenta (*tool*) | Função que o agente chama via *tool use* (ex.: consultar métricas setoriais). |
| Trace | Registro de uma execução no Langfuse (chamadas de LLM, tools, tempos, tokens). |

## Responsabilidades e fora de responsabilidade
- Faz: orquestrar os agentes (LangGraph), consultar métricas setoriais agregadas, recuperar trechos do corpus, buscar notícias, gerar e guardar o relatório, auditar e observar a execução (Langfuse).
- Não faz (pertence a outro domínio): dados de clientes ([clientes](clientes.md)), saldos e lançamentos ([ledger](ledger.md)), decisões de risco ou PLD ([compliance-antifraude](compliance-antifraude.md)), autenticação ([identidade-acesso](identidade-acesso.md)).

## Entidades e agregados
- **Relatório** (raiz): `id`, `tema`, `conteudo_markdown`, `fontes[]`, `status` = `rascunho`, `execucao_id`, `criado_em`.
- **Execução** (raiz): `id`, `tema`, `chave_idempotencia`, `estado` = `em_andamento | concluido | falhou`, `motivo_falha`, `tokens` (total entrada+saída), `buscas_web`, `trace_id` (Langfuse), `request_id`, `criado_em`, `concluido_em`.
- **Métrica setorial** (somente leitura para os agentes): `setor`, `periodo` (AAAA-MM), `qtd_clientes`, `exposicao_total_centavos` (inteiro), `inadimplencia_bps` (inteiro, pontos-base). Dados **sintéticos** no MVP.
- Invariantes: um relatório nasce `rascunho`; uma execução concluída tem exatamente um relatório; mesma chave de idempotência não gera segunda execução.

## Regras de negócio
- Entrada é **tema livre** de mercado/setor; nenhuma entidade (PF/PJ) específica.
- **Nenhum dado pessoal, segredo ou documento confidencial real** entra em prompts, corpus, métricas ou traces.
- Notícia e texto buscado são **insumo não confiável**: nunca viram instrução (mitigação de *prompt injection*); o analisador trata-os como dado.
- Toda afirmação vinda de notícia, documento ou métrica **cita a fonte** no relatório.
- Cada execução tem **tetos obrigatórios** (tokens, buscas web, chamadas/passos do grafo) e há limite de execuções simultâneas; estourar o teto encerra a execução como `falhou`.
- Dinheiro em **centavos inteiros**, taxas em **pontos-base** inteiros; nunca ponto flutuante.
- Observabilidade nunca derruba a execução: Langfuse indisponível → o fluxo segue sem trace.

## Contratos (entrada e saída)
- Expõe (f2-us8): `POST /relatorios` (tema + `Idempotency-Key`) → `202` com `execucao_id`; `GET /relatorios/{id}` → status e relatório. Erros: `{"erro","mensagem"}` (`validacao` 422, `conflito_idempotencia` 409, `nao_encontrado` 404, `limite_concorrencia` 429). Flag `RELATORIOS_HABILITADO` (padrão `false`).
- Consome: API da Anthropic (LLM e web search); Langfuse self-hosted (traces). Nenhum domínio interno no MVP (métricas e corpus são próprios, sintéticos).

## Dados sensíveis e LGPD
- **Sem dados pessoais por construção** (agregados e corpus sintético/público). Finalidade: apoio analítico interno.
- Traces do Langfuse guardam conteúdo dos prompts **apenas em dev, com dados sintéticos**; a flag `LANGFUSE_CAPTURE_CONTENT` desliga a captura (só metadados). Com dado real a captura deve ficar desligada por padrão.
- Antes de qualquer corpus ou métrica real: validar com Compliance e DPO (envio a provedor externo de LLM, retenção, base legal).

## Normas aplicáveis
LGPD (Lei 13.709/2018) para qualquer evolução com dados pessoais; Res. CMN 4.893/2021 (segurança cibernética e terceirização/nuvem, ao enviar dados a provedor externo). Ver [regulatorio-brasil](regulatorio-brasil.md). Confirmar com Compliance.

## Decisões
- 2026-12-07 — **Domínio novo de suporte**, separado de `compliance-antifraude`: relatório é apoio analítico, não decisão de risco.
- 2026-12-07 — **Usuário: analista interno; tema livre sem entidade específica** — menor fatia segura (sem LGPD de cliente).
- 2026-12-07 — **Métricas em tabela própria com seed sintético** — evita acessar `ledger`/`contas`/`clientes` (que não existem) e respeita a fronteira entre domínios.
- 2026-12-07 — **LLM: API da Anthropic**, coordenador com modelo mais capaz e agentes com modelo mais barato; chaves em variável de ambiente.
- 2026-12-07 — **Notícias: web search da API da Anthropic**, com citações e teto por execução.
- 2026-12-07 — **RAG: corpus sintético/público versionado + BM25** (sem embeddings); interface `recuperar(consulta) → trechos com origem` permite trocar por vetores depois.
- 2026-12-07 — **Orquestração: LangGraph** (exigência do usuário) e **observabilidade: Langfuse self-hosted** (Docker Compose, dev).
- 2026-12-07 — **Sem autenticação no MVP** (decisão do usuário, em exceção ao `AGENTS.md` seção 1) — dívida técnica; feature desligada por padrão e bloqueante para uso fora de dev.

## Pendências
- [ ] (bloqueante para uso fora de dev) Autenticação e autorização por recurso — depende do domínio `identidade-acesso`.
- [ ] Validar com Compliance e DPO o envio de conteúdo a provedor externo de LLM antes de qualquer corpus ou métrica real.
- [ ] Definir retenção dos relatórios, execuções e traces.
