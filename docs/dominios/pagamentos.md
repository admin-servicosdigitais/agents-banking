# Pagamentos e Transferências

| Campo         | Valor      |
|---------------|------------|
| Tipo          | **Core**   |
| Status        | Rascunho   |
| Dono          | -          |
| Atualizado em | 2026-12-07 |

## Propósito
Orquestrar a **intenção de pagamento** (transferência entre contas, Pix e, futuramente, TED/boleto) até a liquidação, usando o Ledger para movimentar valor.

## Responsabilidades e fora de responsabilidade
- Faz: validar a ordem, aplicar limites, acionar antifraude, manter o estado da ordem, chamar o Ledger, tratar falhas e estornos.
- Não faz: guardar saldo (→ Ledger); autenticar (→ Identidade).

## Entidades e agregados
- **OrdemDePagamento** (agregado raiz): `id`, `idempotencyKey`, origem, destino, `valor` (centavos) e moeda, finalidade, estado.
- Estados: `Criada` → `Em análise` → `Aprovada` → `Liquidada` | `Rejeitada` | `Falhou` → (`Estornada`).

## Regras de negócio
- Toda ordem exige **chave de idempotência** fornecida pelo cliente.
- Origem e destino devem estar `Ativas`; valor > 0; origem ≠ destino.
- Autorização por recurso: só o titular movimenta a própria conta.
- Liquidação interna: um único lançamento atômico no Ledger.
- Pix (futuro): liquidação **externa** via SPI do BACEN — exige estado intermediário, confirmação e conciliação; fora do MVP inicial.

## Contratos
- Expõe: `POST /pagamentos` (com `Idempotency-Key`), `GET /pagamentos/{id}`; eventos `PagamentoLiquidado`, `PagamentoRejeitado`.
- Consome: Contas (estado), Ledger (lançamento), Compliance (decisão), Identidade (sujeito autenticado).

## Normas aplicáveis
Res. BCB 1/2020 (regulamento do Pix); Lei 12.865/2013 (arranjos e instituições de pagamento); Res. BCB 80/2021 (instituições de pagamento). Ver [regulatorio-brasil](regulatorio-brasil.md).

## Decisões
- 2026-12-07 — MVP começa pela **transferência interna** (mesma instituição): menor fatia vertical, sem dependência do SPI.

## Pendências
- [ ] Limites por transação/dia e horário noturno (definir na feature de transferência).
