# Domínios

Mapa de domínios do banco. Segue **DDD estratégico** (subdomínios e *bounded contexts*) e a visão de **capacidades de negócio** da arquitetura corporativa (inspirada em BIAN e TOGAF), reduzida ao que o MVP exige.

> Fonte da verdade do **vocabulário, das fronteiras e das regras de negócio transversais**. Features e USs **referenciam** estes documentos; não os duplicam.

## Princípios de estruturação
1. **Um domínio = uma capacidade de negócio**, com dono, linguagem própria e dados próprios (*bounded context*).
2. **Sem acesso direto ao dado de outro domínio**: integração por contrato (API ou evento). Referencie por ID.
3. **Dinheiro e saldo têm uma única fonte da verdade**: o domínio `ledger`. Saldo é derivado dos lançamentos.
4. **Core investe-se; genérico compra-se/simplifica-se**: só o core justifica modelagem sofisticada no MVP.
5. **Modular monolith antes de microsserviços**: domínios são módulos com fronteira explícita; separar em serviços é decisão futura e reversível.
6. **Regulação é restrição de domínio**, não detalhe de implementação: cada domínio lista as normas que o afetam.

## Mapa de domínios

| Domínio | Tipo | Capacidade | Documento |
|---|---|---|---|
| Clientes | Suporte | Cadastro, KYC e consentimentos | [clientes](clientes.md) |
| Contas | **Core** | Ciclo de vida da conta de pagamento/depósito | [contas](contas.md) |
| Ledger | **Core** | Lançamentos imutáveis, partidas dobradas e saldo | [ledger](ledger.md) |
| Pagamentos e Transferências | **Core** | Transferência interna, Pix e (futuro) TED/boleto | [pagamentos](pagamentos.md) |
| Compliance, PLD/FT e Antifraude | Suporte | Prevenção à lavagem, sanções, limites e risco | [compliance-antifraude](compliance-antifraude.md) |
| Identidade e Acesso | Genérico | Autenticação, autorização e sessões | [identidade-acesso](identidade-acesso.md) |
| Inteligência Setorial | Suporte | Relatórios setoriais gerados por fluxo de agentes de IA (rascunho para revisão humana) | [inteligencia-setorial](inteligencia-setorial.md) |

Transversais (não são domínios de negócio, valem para todos): auditoria, logs estruturados, correlação de requisições e observabilidade — ver `AGENTS.md` seção 1.

## Mapa de contextos (relações)

```
Identidade e Acesso ──(autentica)──────────► todos os domínios
Clientes ──(cliente aprovado)──► Contas ──(abre conta)──► Ledger
                                   ▲                        ▲
Pagamentos ──(consulta estado)─────┘                        │
Pagamentos ──(registra lançamentos, idempotente)────────────┘
Compliance/Antifraude ◄──(avalia antes de)── Pagamentos / Clientes
Inteligência Setorial ──(LLM, web search, traces)──► serviços externos (isolado: sem dados de outros domínios no MVP)
```

Padrões de relação: `Clientes → Contas` e `Pagamentos → Ledger` são **cliente/fornecedor** (o consumidor depende do contrato do fornecedor); `Compliance` é **conformista** às normas do BACEN/COAF; `Identidade` é **serviço genérico** (open host).

## Documentos de apoio
- [glossario.md](glossario.md) — linguagem ubíqua (termos do SFN e do projeto).
- [regulatorio-brasil.md](regulatorio-brasil.md) — normas e princípios do sistema financeiro brasileiro e seu impacto.
- [principios-bancarios.md](principios-bancarios.md) — princípios de engenharia bancária (dinheiro, ledger, idempotência etc.).
- [_template.md](_template.md) — modelo para novos domínios.

## Convenções
- Arquivo: `docs/dominios/<slug-em-kebab-case>.md` (sem acentos). Nome da pasta: `dominios`.
- Novo domínio ou mudança de fronteira → atualize este README e o mapa de contextos **no mesmo commit**.
- Decisões difíceis de reverter (fronteira, modelo de dados, contrato) vão na seção "Decisões" do domínio, com justificativa.
- Uma feature ou US que toque um domínio deve linkar o documento do domínio e, se alterar regra/vocabulário/contrato, atualizá-lo.
