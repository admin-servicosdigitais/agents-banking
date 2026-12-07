# f1 — Endpoint hello world (esqueleto técnico)

| Campo         | Valor      |
|---------------|------------|
| Status        | Concluída  |
| Atualizado em | 2026-12-07 |

## Contexto e problema
O repositório só tem documentação. Antes de construir funcionalidades bancárias, é preciso provar que o serviço sobe, responde por HTTP e que a esteira de testes funciona de ponta a ponta (*walking skeleton*). Persona: o time de desenvolvimento. A feature não tem valor de negócio direto.

**Domínios afetados:** nenhum (feature transversal). Não move dinheiro nem usa dados pessoais. Ver [`docs/dominios/README.md`](../dominios/README.md).

## Resultado esperado / critério de sucesso do MVP
- A aplicação sobe localmente e `GET /hello` retorna `200` com `{"message": "hello world"}`.
- Um teste automatizado cobre esse caso e passa.

## Fluxo principal
1. O cliente HTTP envia `GET /hello`.
2. O serviço responde `200` com corpo JSON `{"message": "hello world"}`.
3. O serviço registra um log estruturado da requisição com ID de correlação.

## Fluxos alternativos e erros relevantes
- Método diferente de GET em `/hello` → `405` (comportamento padrão do framework).
- Caminho inexistente → `404` (comportamento padrão do framework).

## Regras de negócio
- Endpoint público, sem autenticação, sem dados sensíveis na resposta ou nos logs.

## Requisitos regulatórios, antifraude e LGPD
- Nenhum dado pessoal é coletado ou tratado; sem impacto regulatório.
- Observabilidade mínima (AGENTS.md, seção 1): log estruturado e correlação de requisições.

## Fora de escopo (MVP)
- Autenticação e autorização.
- Banco de dados.
- Health check e readiness.
- Versionamento de API.
- Docker, CI e deploy.
- Qualquer outro endpoint.

## Dependências
- Nenhuma.

## Segmentação de USs
> Apenas listadas aqui; o refinamento técnico acontece em cada US (`docs/us/`).

| # | US | Objetivo | Status |
|---|----|----------|--------|
| 1 | [f1-us1-criar-esqueleto-fastapi](../us/f1-us1-criar-esqueleto-fastapi.md) | Criar a estrutura do projeto FastAPI: pastas, dependências, lint e configuração de testes. | Concluída |
| 2 | [f1-us2-expor-endpoint-hello](../us/f1-us2-expor-endpoint-hello.md) | Expor `GET /hello` com teste automatizado e log estruturado com correlação. | Concluída |

## Decisões registradas
- **Stack: Python + FastAPI** — escolha do usuário (2026-12-07). Decisão difícil de reverter, vale para o projeto inteiro. Alternativas apresentadas: Java 21 + Spring Boot (recomendada pelo agente), TypeScript + NestJS.
- **Contrato: `GET /hello` → `200` JSON `{"message": "hello world"}`** — JSON é o formato que as APIs do banco usarão, então o esqueleto já valida o contrato real. Sem versão no caminho por ser endpoint descartável.
- **Duas USs (esqueleto e endpoint)** — a primeira fixa a estrutura do projeto, difícil de reverter; a segunda é trivial.

## Pendências
- Nenhuma.
