# AGENTS.md

Instruções para qualquer agente de IA que trabalhe neste repositório (projeto bancário, em fase de **MVP**).

Idioma: documentos e comunicação em **português (pt-BR)**. Código e identificadores seguem a convenção do projeto.

---

## 1. Princípio orientador: MVP

O objetivo é validar valor com o **menor escopo seguro**. Antes de propor ou implementar qualquer coisa, **pesquise e aplique as melhores práticas de implementação para MVP**:

- **Menor fatia vertical que entregue valor**: prefira uma funcionalidade ponta a ponta simples a várias camadas incompletas.
- **Simplicidade antes de generalização**: sem abstrações, configurações ou extensibilidade que nenhuma US atual exija (YAGNI). Evite microsserviços, filas e cache sem necessidade comprovada.
- **Decisões reversíveis**: registre decisões difíceis de reverter (modelo de dados, contratos públicos) e adie as demais.
- **Tecnologia conhecida e consolidada** em vez de novidade.
- **Testes nos caminhos críticos** (regras de negócio, dinheiro, autorização) em vez de cobertura cega.
- **Observabilidade mínima desde o início**: logs estruturados, correlação de requisições, trilha de auditoria.
- **Dívida técnica explícita**: se um atalho for tomado por ser MVP, registre-o em "Pendências" da US.

### Requisitos inegociáveis mesmo em MVP (domínio bancário)
Estes itens **não** podem ser cortados para ganhar velocidade:

- **Valores monetários**: nunca use ponto flutuante. Use inteiros em centavos ou decimal de precisão fixa, com moeda explícita.
- **Consistência e atomicidade**: operações que movem saldo são transacionais, com **idempotência** (chave de idempotência) para evitar duplicidade.
- **Ledger/auditoria**: todo movimento é registrado de forma imutável e rastreável (partidas dobradas ou equivalente justificado).
- **Segurança**: autenticação, autorização por recurso, validação de entrada, segredos fora do código, sem dados sensíveis (senha, token, documento completo, cartão) em logs.
- **Privacidade (LGPD)**: colete o mínimo de dados pessoais e documente a finalidade.
- **Concorrência**: previna saldo negativo indevido e condições de corrida (locks/optimistic locking/constraints).

Se uma demanda conflitar com esses itens, **pare e pergunte** ao usuário.

---

## 2. Estrutura de documentação

```
docs/
├── dominios/   # arquitetura de domínios (DDD/capacidades de negócio): fonte da verdade de fronteiras, vocabulário e regras transversais
├── features/   # uma funcionalidade por arquivo: f1-criar-conta.md, f2-transferir-valores.md, ...
└── us/         # uma User Story por arquivo, vinculada a uma feature
```

Templates: `docs/dominios/_template.md`, `docs/features/_template.md` e `docs/us/_template.md`.

### 2.1 Domínios (`docs/dominios/`)
Estruturados conforme DDD estratégico e arquitetura corporativa (capacidades de negócio, *bounded contexts*). Ponto de entrada: [`docs/dominios/README.md`](docs/dominios/README.md) (mapa de domínios e de contextos).

| Arquivo | Conteúdo |
|---|---|
| `README.md` | Princípios, mapa de domínios (core/suporte/genérico) e relações entre contextos |
| `<dominio>.md` | Um domínio: propósito, responsabilidades, agregados, regras, contratos, LGPD, normas, decisões |
| `glossario.md` | Linguagem ubíqua (termos do SFN e do projeto) |
| `principios-bancarios.md` | Princípios de engenharia bancária |
| `regulatorio-brasil.md` | Normas e princípios regulatórios do sistema financeiro brasileiro |

Regras:
- Toda feature e US **deve declarar os domínios que toca** e linkar seus documentos.
- Regras de negócio, vocabulário e contratos de um domínio vivem **no documento do domínio**; features/USs referenciam, não duplicam.
- Nenhum domínio acessa dados de outro diretamente: integração por contrato (API/evento), referenciando por ID.
- Mudou fronteira, termo, regra ou contrato de domínio → atualize o documento do domínio (e o `README.md`/mapa de contextos, se for o caso) **no mesmo trabalho**.
- Citações normativas em `regulatorio-brasil.md` não são parecer jurídico: confirme com Compliance antes de uma US depender delas.

### Nomenclatura
- **Features**: `docs/features/f<N>-<slug-em-kebab-case>.md`
  - `N` é **crescente e nunca reutilizado**. Para achar o próximo número, liste `docs/features/` e some 1 ao maior existente.
  - Exemplos: `f1-criar-conta.md`, `f2-transferir-valores.md`, `f3-efetuar-pix.md`.
- **User Stories**: `docs/us/f<N>-us<M>-<slug-em-kebab-case>.md`
  - `N` é a feature de origem; `M` é a sequência da US dentro dela (começa em 1).
  - Exemplo: `docs/us/f2-us1-validar-saldo-origem.md`.
- **Domínios**: `docs/dominios/<slug-em-kebab-case>.md` (a pasta chama-se `dominios`, sem acento).
- Slugs: minúsculos, sem acentos, sem espaços.

---

## 3. Fluxo de trabalho

```
Nova demanda ──► grill-me (negócio) ──► Feature (docs/features) ──► refinamento de cada US
                                                                        │
                                                       grill-me (técnico) ──► US refinada ──► implementação
```

### 3.1 Nova funcionalidade → documento de feature

Sempre que surgir uma nova funcionalidade:

0. **Consulte `docs/dominios/`**: identifique os domínios afetados, o glossário e as normas aplicáveis antes de perguntar ao usuário.
1. **Execute o grill-me de negócio** (seção 4) até a demanda estar clara. **Não crie o documento antes disso.**
2. Defina o próximo número `N` e crie `docs/features/f<N>-<slug>.md` a partir do template.
3. No documento de feature, inclua a **segmentação das USs** que precisarão ser criadas (título e objetivo de cada uma, em ordem sugerida de entrega). Elas são apenas listadas; **ainda não são refinadas**.
4. Crie, em `docs/us/`, o arquivo de cada US listada com status `Rascunho` (apenas o cabeçalho e o objetivo). O refinamento vem depois.
5. Apresente o resumo ao usuário e peça validação.

### 3.2 Refinamento de US

Quando o usuário pedir para refinar uma US (ou ela for a próxima da fila):

1. Leia a feature de origem, as USs relacionadas e os documentos dos domínios afetados (`docs/dominios/`).
2. **Execute o grill-me técnico** (seção 4) para alinhar a demanda técnica e o que precisa ser desenvolvido.
3. Atualize o documento da US: critérios de aceite, desenho técnico, escopo, fora de escopo, testes esperados.
4. Mova o status para `Refinada` somente quando **não houver pendência bloqueante**.
5. Só implemente uma US com status `Pronta para desenvolvimento`, aprovada pelo usuário.

### 3.3 Implementação
- Siga estritamente o escopo da US. Escopo novo vira nova US (ou ajuste da feature), não "aproveitamento".
- Ao concluir, atualize status e pendências da US e, se necessário, a feature e os documentos de domínio afetados.

### 3.4 Commits e push (conclusão de US)
O repositório é de aprendizado: preservar o histórico no remoto é parte do objetivo.

- Ao **concluir uma US**, faça **commits atômicos**: cada commit contém uma única mudança lógica e coesa (ex.: migração, regra de negócio, endpoint, testes, atualização de docs), com mensagem clara explicando o porquê.
- Não misture assuntos diferentes no mesmo commit nem deixe o repositório quebrado entre commits.
- Atualize o status/pendências da US (`Concluída`) em commit próprio, ao final.
- Após concluir a US, faça **push para `main`** (`origin`). Não deixe trabalho concluído apenas local.
- Nunca use `--force` em `main`. Não commite segredos nem dados reais.

---

## 4. Grill-me

**Grill-me** é uma entrevista rigorosa e iterativa. Você é o questionador: não assuma, não preencha lacunas com suposições silenciosas.

Regras:
- Faça **uma pergunta por vez** (ou um bloco curto e coeso), priorizando as que mais destravam as demais.
- Para cada pergunta, **ofereça uma recomendação** baseada em boas práticas de MVP e explique em uma frase o porquê.
- Se a resposta puder ser descoberta no repositório ou na documentação, **consulte lá em vez de perguntar**.
- Aponte contradições, riscos e conflitos com os requisitos inegociáveis (seção 1).
- Continue até não restarem ambiguidades relevantes; então **resuma o entendimento** e peça confirmação.
- Registre o que ficou em aberto como **pendência**, não como suposição.

### 4.1 Grill-me de negócio (para features)
Cubra, no mínimo:
- Problema e quem é o usuário/persona; qual resultado de negócio se espera.
- Critério de sucesso do MVP (como saberemos que funcionou?).
- Fluxo principal e fluxos alternativos/erros relevantes.
- Regras de negócio (limites, taxas, prazos, horários, estados possíveis).
- Requisitos regulatórios, de compliance, antifraude e LGPD (parta de `docs/dominios/regulatorio-brasil.md`).
- O que está **fora do escopo** do MVP e pode ficar para depois.
- Dependências de outras features ou de terceiros.
- Como será dividida em USs pequenas e entregáveis.

### 4.2 Grill-me técnico (para refinamento de US)
Cubra, no mínimo:
- Componentes/módulos afetados e fronteiras entre eles (confira o mapa em `docs/dominios/README.md`).
- Modelo de dados (entidades, migrações, constraints, índices) e política de dinheiro/precisão.
- Contratos: endpoints/eventos, payloads, códigos de erro, versionamento.
- Transações, **idempotência**, concorrência e consistência.
- Autenticação, autorização, validações, dados sensíveis.
- Auditoria, logs e métricas.
- Integrações externas e comportamento em falha (timeout, retry, fallback).
- Estratégia de testes (unitário, integração, contrato) e dados de teste.
- Migração/rollout, feature flag e plano de reversão.
- Alternativas consideradas e por que a escolhida é a mais simples que atende.

---

## 5. Cabeçalho obrigatório de US (status e pendências)

Toda US começa com este cabeçalho (ver `docs/us/_template.md`):

```markdown
# f<N>-us<M> — <Título>

| Campo        | Valor                          |
|--------------|--------------------------------|
| Feature      | [f<N>-<slug>](../features/f<N>-<slug>.md) |
| Status       | Rascunho                       |
| Pendências   | <n> abertas (<n> bloqueantes)  |
| Atualizado em| AAAA-MM-DD                     |
| Responsável  | -                              |

## Pendências
- [ ] (bloqueante) <descrição> — dono: <quem> 
- [ ] <descrição não bloqueante>
```

### Ciclo de status
`Rascunho` → `Em refinamento` → `Refinada` → `Pronta para desenvolvimento` → `Em desenvolvimento` → `Concluída`
(estados laterais: `Bloqueada`, `Cancelada` — sempre com motivo na seção de pendências)

Regras:
- Mantenha o contador de **Pendências** e a data **Atualizado em** sincronizados a cada edição.
- Não avance para `Refinada` ou `Pronta para desenvolvimento` com pendência bloqueante aberta.
- Pendência resolvida é marcada `[x]` com a decisão tomada, não apagada.

---

## 6. Regras gerais para o agente

- **Pergunte antes de assumir** em qualquer ponto ambíguo que afete regra de negócio, dinheiro ou segurança.
- **Não implemente** funcionalidade sem feature e US documentadas e aprovadas.
- Mantenha os documentos como **fonte da verdade**: se o código divergir, atualize o documento (ou sinalize a divergência).
- Prefira mudanças pequenas, revisáveis e com testes.
- Ao pesquisar melhores práticas, cite a fonte/justificativa na decisão registrada na US ou na feature.
- Nunca commite segredos, dados reais de clientes ou credenciais.
