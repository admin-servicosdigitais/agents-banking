# Identidade e Acesso

| Campo         | Valor      |
|---------------|------------|
| Tipo          | Genérico   |
| Status        | Rascunho   |
| Dono          | -          |
| Atualizado em | 2026-12-07 |

## Propósito
Autenticar usuários e serviços e fornecer a identidade para **autorização por recurso** nos demais domínios.

## Responsabilidades e fora de responsabilidade
- Faz: credenciais, sessão/token, MFA, recuperação de acesso, emissão da identidade (`sub`) consumida pelos domínios.
- Não faz: decidir se o usuário pode agir sobre uma conta (cada domínio autoriza o próprio recurso).

## Regras de negócio e segurança
- Preferir solução consolidada (IdP/biblioteca madura) a implementação própria de criptografia/credenciais.
- Senhas com hash adaptativo (argon2id/bcrypt); nunca em log; tokens de curta duração; MFA para operações que movem valor.
- Bloqueio progressivo contra força bruta; eventos de segurança auditados.
- Segredos fora do código (variáveis de ambiente/gerenciador de segredos).

## Contratos
- Expõe: token com `sub` e escopos; evento `LoginFalhou`/`SessaoEncerrada`.
- Consome: Clientes (vínculo usuário ↔ cliente).

## Normas aplicáveis
Res. CMN 4.893/2021 (segurança cibernética); LGPD (segurança e prevenção, art. 6º, VII e VIII). Ver [regulatorio-brasil](regulatorio-brasil.md).

## Pendências
- [ ] Definir IdP/biblioteca e política de MFA do MVP.
