# Glossário (linguagem ubíqua)

Termos usados em features, USs e código. Em caso de conflito, este documento prevalece; ajuste-o no mesmo commit que introduzir um termo novo.

| Termo | Definição |
|---|---|
| BACEN / BCB | Banco Central do Brasil; regula e supervisiona o SFN. |
| CMN | Conselho Monetário Nacional; edita as diretrizes (resoluções CMN). |
| SFN | Sistema Financeiro Nacional. |
| COAF | Conselho de Controle de Atividades Financeiras; recebe comunicações de operações suspeitas. |
| PLD/FT | Prevenção à Lavagem de Dinheiro e ao Financiamento do Terrorismo. |
| KYC | *Know Your Customer* — identificação e qualificação do cliente. |
| PEP | Pessoa Exposta Politicamente; exige diligência reforçada. |
| LGPD | Lei Geral de Proteção de Dados (Lei 13.709/2018). |
| Conta de pagamento | Conta para movimentar recursos em reais, sem remuneração/crédito próprio, mantida por instituição de pagamento ou banco. |
| Conta de depósito | Conta à vista/poupança mantida por instituição financeira. |
| Titular | Pessoa (cliente) dona da conta. |
| Lançamento | Registro imutável de um movimento, composto de partidas que somam zero. |
| Partida | Débito ou crédito de um valor em uma conta dentro de um lançamento. |
| Partidas dobradas | Todo débito tem crédito de mesmo valor; garante integridade contábil. |
| Estorno | Lançamento compensatório que reverte outro; nunca se edita o original. |
| Saldo | Soma das partidas de uma conta; derivado, não editável. |
| Saldo disponível | Saldo menos bloqueios/reservas. |
| Chave de idempotência | Identificador enviado pelo cliente que garante que repetir a requisição não duplica o efeito. |
| Pix | Arranjo de pagamentos instantâneos do BACEN (24x7), liquidado no SPI. |
| SPI | Sistema de Pagamentos Instantâneos. |
| Chave Pix | Apelido (CPF, e-mail, telefone, aleatória) que aponta para uma conta no DICT. |
| DICT | Diretório de Identificadores de Contas Transacionais. |
| TED / DOC | Transferências interbancárias (TED é no mesmo dia; DOC foi descontinuado). |
| ISPB | Identificador de Sistema de Pagamentos Brasileiro da instituição (8 dígitos). |
| Centavo | Menor unidade monetária; valores trafegam como inteiros em centavos. |
| Agente (IA) | Nó de um fluxo de IA com papel definido (coordenador, pesquisador, contexto, analisador). Ver [inteligencia-setorial](inteligencia-setorial.md). |
| RAG | *Retrieval-Augmented Generation*: recuperar trechos de um corpus e fornecê-los ao LLM como contexto. |
| Tool use | Capacidade do LLM de chamar funções (ferramentas) definidas pela aplicação. |
| LangGraph | Biblioteca de orquestração de agentes como grafo com estado. |
| Langfuse | Plataforma de observabilidade (traces) de aplicações com LLM; self-hosted no projeto. |
| Métrica setorial | Dado agregado por setor e período, sem identificar pessoa. |
| Ponto-base (bps) | 1/100 de ponto percentual; usado como inteiro para taxas. |
