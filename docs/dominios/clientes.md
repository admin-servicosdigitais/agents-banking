# Clientes

| Campo         | Valor      |
|---------------|------------|
| Tipo          | Suporte    |
| Status        | Rascunho   |
| Dono          | -          |
| Atualizado em | 2026-12-07 |

## Propósito
Manter o cadastro do titular (pessoa física no MVP), conduzir o **KYC** (*Conheça seu Cliente*) e registrar consentimentos. É pré-requisito para abrir conta.

## Responsabilidades e fora de responsabilidade
- Faz: cadastro, validação de CPF, verificação de identidade, estado do cliente, consentimentos LGPD.
- Não faz: autenticação (→ Identidade e Acesso), saldo/conta (→ Contas), avaliação de risco PLD (→ Compliance).

## Entidades e agregados
- **Cliente** (agregado raiz): `id`, nome, CPF, data de nascimento, contato, estado.
- Estados: `Em análise` → `Aprovado` | `Reprovado`; `Aprovado` → `Bloqueado` → `Encerrado`.
- Invariante: um CPF ativo corresponde a no máximo um cliente.

## Regras de negócio
- Só cliente `Aprovado` pode ter conta.
- Coleta mínima de dados (LGPD, art. 6º, III); cada dado tem finalidade documentada.
- CPF é identificador sensível: armazenar protegido e **mascarar em logs e respostas** (ex.: `***.456.789-**`).

## Contratos
- Expõe: `ClienteAprovado`, `ClienteBloqueado` (eventos); consulta de estado por `clienteId`.
- Consome: Compliance (resultado de triagem KYC/sanções).

## Normas aplicáveis
LGPD; Lei 9.613/1998 e Circular BCB 3.978/2020 (identificação do cliente); Res. CMN 4.753/2019 e Res. BCB 96/2021 (abertura de conta). Ver [regulatorio-brasil](regulatorio-brasil.md).

## Decisões
- 2026-12-07 — MVP cobre apenas pessoa física; PJ fica para depois (reduz regras de beneficiário final).

## Pendências
- [ ] (bloqueante para a US de cadastro) Definir provedor/método de verificação de identidade.
