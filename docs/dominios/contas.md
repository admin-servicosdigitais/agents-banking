# Contas

| Campo         | Valor      |
|---------------|------------|
| Tipo          | **Core**   |
| Status        | Rascunho   |
| Dono          | -          |
| Atualizado em | 2026-12-07 |

## Propósito
Gerir o **ciclo de vida** da conta (abertura, bloqueio, encerramento) e suas propriedades (titular, moeda, limites). **Não é dona do saldo**: o saldo é consultado no [ledger](ledger.md).

## Responsabilidades e fora de responsabilidade
- Faz: abrir/bloquear/encerrar conta, número e identificação da conta, vínculo com o titular, regras de elegibilidade.
- Não faz: lançar valores (→ Ledger), validar identidade (→ Clientes), decidir risco (→ Compliance).

## Entidades e agregados
- **Conta** (agregado raiz): `id`, `clienteId`, tipo (conta de pagamento no MVP), moeda (`BRL`), estado.
- Estados: `Ativa` ↔ `Bloqueada` → `Encerrada` (terminal). Encerramento exige saldo zero.
- Invariantes: conta pertence a exatamente um titular; conta `Encerrada` não aceita lançamentos.

## Regras de negócio
- Abertura apenas para cliente `Aprovado`.
- Bloqueio impede débito; crédito conforme regra regulatória (a definir na US).
- Mudanças de estado são auditadas (quem, quando, motivo).

## Contratos
- Expõe: `ContaAberta`, `ContaBloqueada`, `ContaEncerrada`; consulta de estado por `contaId`.
- Consome: Clientes (estado do cliente); Ledger (saldo para encerrar).

## Normas aplicáveis
Res. BCB 96/2021 (contas de pagamento); Res. CMN 4.753/2019 (contas de depósito); Res. CMN 4.949/2021 (relacionamento com clientes). Ver [regulatorio-brasil](regulatorio-brasil.md).

## Decisões
- 2026-12-07 — Conta de pagamento em BRL como único tipo do MVP (menor escopo regulatório e de produto).

## Pendências
- [ ] Definir formato do identificador de conta (agência/conta/dígito vs. ID opaco) — decisão difícil de reverter.
