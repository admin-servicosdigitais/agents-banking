# Compliance, PLD/FT e Antifraude

| Campo         | Valor      |
|---------------|------------|
| Tipo          | Suporte    |
| Status        | Rascunho   |
| Dono          | -          |
| Atualizado em | 2026-12-07 |

## Propósito
Reduzir risco regulatório e de fraude: **PLD/FT** (prevenção à lavagem de dinheiro e ao financiamento do terrorismo), verificação de sanções/PEP, limites e monitoramento de transações.

## Responsabilidades e fora de responsabilidade
- Faz: decisão `Permitir | Revisar | Bloquear` para cliente e operação, regras de limite e velocidade, registro de alertas, apoio à comunicação ao COAF.
- Não faz: executar bloqueio de conta (solicita a Contas); movimentar valor.

## Regras de negócio (MVP)
- Regras simples e determinísticas (limite por valor, por período, velocidade) antes de qualquer modelo estatístico.
- Toda decisão é registrada com motivo e entradas (trilha de auditoria).
- Operações suspeitas geram **alerta** para análise humana; comunicação ao COAF é processo manual no MVP.
- Ausência de resposta do serviço de risco → comportamento **fail-closed** para operações que movem valor.

## Contratos
- Expõe: `avaliarCliente(clienteId)`, `avaliarOperacao(ordem)` → decisão + motivo.
- Consome: Clientes e Pagamentos (dados da operação).

## Dados sensíveis e LGPD
Tratamento com base em obrigação legal/regulatória (LGPD, art. 7º, II); retenção conforme norma; acesso restrito e auditado.

## Uso de IA (nota)
Relatórios gerados por IA ([inteligencia-setorial](inteligencia-setorial.md)) são apoio analítico em rascunho e **não** alimentam decisões de PLD/FT. Qualquer uso de IA em decisão sobre pessoas exige nova análise de Compliance e LGPD (art. 20, revisão de decisões automatizadas).

## Normas aplicáveis
Lei 9.613/1998; Circular BCB 3.978/2020; Carta-Circular BCB 4.001/2020 (operações suspeitas); Res. CMN 4.893/2021 (segurança cibernética). Ver [regulatorio-brasil](regulatorio-brasil.md).

## Pendências
- [ ] Definir fonte de listas de sanções/PEP.
- [ ] Definir limites iniciais do MVP.
