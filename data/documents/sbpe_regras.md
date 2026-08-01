# SBPE — Financiamento com recursos da poupança (Resumo)

> Resumo didático da equipe para uso acadêmico (RealEstate Expert). Baseado em material
> público de bancos e do Banco Central; valores **simplificados** e datados (snapshot 2026-07).
> **Não é aconselhamento financeiro.** Provenance em `data/SOURCES.md`.

## O que é

O **SBPE** (Sistema Brasileiro de Poupança e Empréstimo) é a modalidade de financiamento
imobiliário lastreada nos **recursos da caderneta de poupança**. É a via usada quando o
imóvel ou a renda **ultrapassam os limites do Minha Casa Minha Vida**, e é oferecida por
vários bancos (Caixa, Banco do Brasil, Itaú, Bradesco, entre outros).

## Características principais

- **Sem teto de renda** (diferente do MCMV); a aprovação depende da **capacidade de pagamento**.
- **Valor do imóvel** mais alto que o MCMV. No projeto, modelamos `max_property_value = 1.500.000`.
- **Entrada mínima** em torno de **20%** do valor do imóvel (`min_down_payment_pct = 20`);
  o financiamento cobre o restante.
- Prazos longos (comumente até 360 meses).
- Sistemas de amortização usuais: **SAC** (parcelas decrescentes) e **Price** (parcelas fixas).
- Possibilidade de uso do **FGTS**, desde que atendidas as regras do fundo.

## Quando o imóvel "aceita" SBPE no grafo

Um imóvel possui `ACCEPTS → SBPE` quando `price_sale <= 1.500.000`. Imóveis acima desse valor
ficam **sem programa de financiamento** no dataset (`accepts_financing = false`), refletindo o
segmento de altíssimo padrão que costuma ser negociado à vista ou por crédito específico.

## Taxas e custos

As taxas de juros variam por banco e perfil de crédito; incidem ainda custos como
seguros obrigatórios (MIP/DFI) e taxa de administração. Compare **CET (Custo Efetivo Total)**
entre bancos antes de decidir — ver `rel_offered_by.csv` para os bancos que ofertam o programa.
