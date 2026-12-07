# Princípios de engenharia bancária

Princípios que orientam o desenho de todos os domínios. Complementam os requisitos inegociáveis da seção 1 do `AGENTS.md`.

1. **Dinheiro é inteiro com moeda.** Centavos em inteiro (ou decimal de precisão fixa) + código ISO 4217 (`BRL`). Arredondamento explícito e documentado; nunca `float`.
2. **Imutabilidade do registro financeiro.** Fatos não se editam; corrigem-se com novos fatos (estorno). Facilita auditoria e reconciliação.
3. **Partidas dobradas.** Todo movimento soma zero; o sistema nunca "cria" ou "perde" dinheiro.
4. **Atomicidade e idempotência.** Uma operação ou ocorre inteira ou não ocorre; repetir a requisição não duplica. Toda escrita financeira tem chave de idempotência.
5. **Consistência forte onde há dinheiro, eventual no resto.** Saldo e lançamentos em uma transação ACID; notificações, relatórios e projeções podem ser assíncronos.
6. **Concorrência controlada.** Constraints, lock otimista ou pessimista para impedir saldo negativo indevido e corridas.
7. **Fail-closed.** Em dúvida (risco indisponível, estado inconsistente), a operação que move valor **não** prossegue.
8. **Menor privilégio e autorização por recurso.** Autenticar não basta; cada ação verifica se o sujeito pode agir naquele recurso.
9. **Rastreabilidade ponta a ponta.** `correlationId` em todas as camadas; trilha de auditoria de quem fez o quê, quando e por quê.
10. **Minimização de dados e sigilo.** Coletar o necessário (LGPD); sigilo bancário (LC 105/2001); mascarar documentos e nunca registrar senha, token ou cartão em log.
11. **Reconciliação.** Todo saldo e toda integração externa são conciliáveis (saldo = soma dos lançamentos; liquidação externa = extrato do parceiro).
12. **Tempo em UTC.** Armazenar instantes em UTC; converter para `America/Sao_Paulo` apenas na apresentação e em regras de horário/dia útil.
13. **Evolução segura.** Migrações reversíveis ou compatíveis; contratos públicos versionados; mudanças de dinheiro com testes nos caminhos críticos.
14. **Simplicidade (MVP).** Modular monolith, tecnologia consolidada, sem fila/cache/microsserviço sem necessidade comprovada.
