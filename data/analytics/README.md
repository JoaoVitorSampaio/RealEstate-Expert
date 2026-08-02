# data/analytics/ — dataset analítico (fora do núcleo do KG)

Dataset de imóveis **processado**, trazido de um projeto anterior. Vive **à parte** do
seed do Knowledge Graph (`data/csv/`, Doc 05): serve para **EDA/curadoria** e para um
eventual **serviço de ML futuro** — que o kit prevê entrando pela porta `EvidenceSource`
(docs/00 §6.4). **Não** alimenta o KG diretamente.

> ⚠️ **Escopo (CLAUDE.md):** "No ML price prediction in scope." Este dataset é insumo de
> análise e do seam `EvidenceSource`; nenhum modelo preditivo faz parte do núcleo do projeto.

## Arquivos

| Arquivo | O que é |
|---|---|
| `features_matrix.csv` | **16.162** anúncios × **101** colunas. Numéricos limpos + one-hot (`com_*`, `posicao_solar_*`, `status_construcao_*`, `bairro_*`, `origem_anuncio_*`). |
| `correlation_analysis.py` | Script de EDA (T4): dedup por assinatura + correlação + seleção de atributos. |
| `correlation_report.md` | Resumo: pares redundantes, top correlações, atributos de baixa informação. |
| `correlation_matrix.csv` | Matriz de correlação completa (para inspeção). |

## Proveniência (regra R5)

| Campo | Valor |
|---|---|
| Fontes | **chavesnamao.com.br** (8.995) + **zapimoveis.com.br** (7.167) — anúncios de venda, apartamentos, João Pessoa/PB |
| Origem | Coletado e processado em projeto anterior do autor; importado em **2026-08-02** |
| Rótulo por linha | `origem_anuncio_{chaves_na_mao,zapimoveis,ambos}` identifica a fonte |
| zapimóveis | ToS/robots mais restritivos que o chavesnamão; a coleta foi feita fora deste repositório. Uso aqui é acadêmico e não-comercial |

## Como usar corretamente (notas do autor da base)

1. **`url_anuncio` é identificador, não feature** — descarte antes de treinar / de correlacionar.
2. **Não faça split aleatório.** O mesmo apartamento físico aparece em vários anúncios. Agrupe por
   **assinatura física** (`preço‰|área|quartos|banheiros|garagens`) — a função de `dataset.py` está
   **replicada** em `correlation_analysis.py::assinatura_imovel`. Sem isso, a métrica mede memorização.
3. **Nulos são de propósito** (`iptu` ~80%, `area_total` ~61%, `suites` ~47%, `condominio` ~54%).
   A imputação fica **dentro do Pipeline, depois do split** — nunca antes.

## Achados da T4 (ver `correlation_report.md`)

Correlação na base **deduplicada por assinatura física**: **14.224** imóveis únicos
(1.393 grupos multi-anúncio / 3.156 anúncios; base com preço válido = 15.987).

- **Nenhum par redundante** com |r| ≥ 0,80 → o conjunto de features é bastante ortogonal.
- Correlações fortes esperadas: `area_util`~`area_total` (+0,76), `preco_venda`~`area_util` (+0,73),
  `suites`~`banheiros` (+0,69), comodidades de lazer entre si (piscina~churrasqueira +0,73).
- **Baixa informação:** `tipo_unidade_apartamento_tipo` (99,6% constante — só há apartamentos) → descartar.

> Obs.: o docstring do `dataset.py` cita 1.050 grupos / 2.328 anúncios; obtemos 1.393 / 3.156
> porque este `features_matrix.csv` (16.162 linhas) é maior do que quando aquele número foi escrito.
> A função de assinatura é idêntica (replicada verbatim).

## Pendências

- [ ] Decisão de time: se algum dia esta base virar fonte do KG (Opção A), reconciliar com o seed curado.
