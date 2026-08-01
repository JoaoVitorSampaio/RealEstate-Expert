# Minha Casa Minha Vida (MCMV) — Regras Resumidas

> Resumo didático elaborado pela equipe para uso acadêmico (RealEstate Expert).
> Baseado em páginas públicas da Caixa/Gov.br; valores **simplificados** e datados
> (snapshot 2026-07). **Não é aconselhamento financeiro**; confirme sempre as regras
> vigentes no agente financeiro. Provenance em `data/SOURCES.md`.

## O que é

O **Minha Casa Minha Vida** é o programa habitacional do Governo Federal, operado
principalmente pela **Caixa Econômica Federal**, para facilitar a compra da casa própria
por famílias de baixa e média renda, com **juros reduzidos**, **subsídio** (desconto no valor
do imóvel) e possibilidade de usar o **FGTS**.

## Faixas de renda (referência simplificada)

| Faixa | Renda familiar mensal (até) | Característica |
|---|---|---|
| Faixa 1 | R$ 2.640 | maior subsídio, menores juros |
| Faixa 2 | R$ 4.400 | subsídio parcial |
| Faixa 3 | R$ 8.000 | juros menores que o mercado, sem subsídio direto |

No dataset, o programa é modelado com `max_income = 8.000` (teto da Faixa 3) e
`max_property_value = 350.000`.

## Limite de valor do imóvel

- O imóvel deve ter valor de venda **até R$ 350.000** (limite urbano de referência usado no projeto).
- No grafo, um imóvel só possui a relação `ACCEPTS → Minha Casa Minha Vida` quando
  `price_sale <= 350.000` (regra 4 do domínio, Doc 01 §5).

## Principais condições

- Destinado à **aquisição de imóvel residencial** (novo ou usado, conforme a faixa).
- **Entrada reduzida** e prazos longos de financiamento (até 360 meses).
- É obrigatório **não possuir outro imóvel** e não ter financiamento habitacional ativo.
- O comprador deve estar com **CPF regular** e passar por análise de crédito.
- Possível uso do **FGTS** para entrada, amortização ou parte das prestações.

## Documentos usuais

Documento de identidade e CPF, comprovante de renda e de estado civil, comprovante de
residência e a documentação do imóvel. Ver `checklist_documentacao_compra.md`.
