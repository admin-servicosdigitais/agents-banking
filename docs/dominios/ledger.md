# Ledger

| Campo         | Valor      |
|---------------|------------|
| Tipo          | **Core**   |
| Status        | Rascunho   |
| Dono          | -          |
| Atualizado em | 2026-12-07 |

## Propósito
Registro **imutável** de todos os movimentos financeiros, em **partidas dobradas**. Única fonte da verdade do saldo.

## Responsabilidades e fora de responsabilidade
- Faz: lançamentos atômicos, cálculo/consulta de saldo, idempotência por chave, extrato, reversões por estorno.
- Não faz: decidir se uma operação é permitida (→ Pagamentos/Compliance); regras de produto.

## Entidades e agregados
- **Lançamento** (transação): conjunto de **partidas** (débito/crédito) que soma zero; `id`, `idempotencyKey`, `correlationId`, data/hora (UTC), origem.
- **Partida**: `contaId` (ou conta contábil interna), sentido, `valor` em **centavos (inteiro)**, `moeda`.
- **Saldo**: derivado das partidas (pode haver projeção materializada, sempre reconciliável).

## Regras de negócio
- Soma de débitos = soma de créditos em cada lançamento (invariante verificada na escrita).
- **Nunca** `UPDATE`/`DELETE` em lançamentos: erro se corrige com lançamento de estorno.
- Mesma `idempotencyKey` com mesmo payload → retorna o resultado original; payload diferente → erro de conflito.
- Saldo disponível não pode ficar negativo (salvo conta interna autorizada): garantido por constraint/lock otimista **dentro da transação**.
- Valores: inteiro em centavos + moeda explícita; sem ponto flutuante.

## Contratos
- Expõe: `registrarLancamento(idempotencyKey, partidas[])`, `consultarSaldo(contaId)`, `consultarExtrato(contaId, período)`; evento `LancamentoRegistrado`.
- Consome: nenhum domínio (é folha da cadeia).

## Normas aplicáveis
COSIF (referência para o plano de contas); retenção de registros (ver [regulatorio-brasil](regulatorio-brasil.md)).

## Decisões
- 2026-12-07 — Partidas dobradas desde o MVP (requisito inegociável de `AGENTS.md`); saldo derivado, não editável.

## Pendências
- [ ] Definir plano de contas interno mínimo (contas de clientes, contrapartida/transitória, tarifas).
- [ ] Definir estratégia de saldo (cálculo por soma vs. projeção com lock).
