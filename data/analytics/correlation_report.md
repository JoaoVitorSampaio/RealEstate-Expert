# T4 — Correlação & seleção de atributos

> EDA de curadoria (não é modelo preditivo). Fontes: chavesnamão + zapimóveis.

- Base: **16162** anúncios × **101** colunas.
- Dedup por **assinatura física** (idêntica a `dataset.py`): **14224** imóveis únicos — 1393 grupos multi-anúncio cobrindo 3156 anúncios (base com preço válido = 15987).
- Correlação calculada na **base deduplicada** (1 imóvel físico → evita viés de memorização).

## Pares redundantes (|r| ≥ 0.8)

_Nenhum par acima do limiar._

## Top 15 correlações mais fortes (sinal geral)

| r | atributo A | atributo B |
|---:|---|---|
| +0.76 | `area_util` | `area_total` |
| -0.75 | `posicao_solar_nao_informado` | `posicao_solar_nascente` |
| +0.73 | `com_piscina` | `com_churrasqueira` |
| +0.73 | `preco_venda` | `area_util` |
| -0.71 | `origem_anuncio_chaves_na_mao` | `origem_anuncio_zapimoveis` |
| +0.70 | `com_academia` | `com_salao_de_festas` |
| +0.70 | `com_teto_em_gesso` | `com_tanque_de_lavar_roupa` |
| -0.70 | `status_construcao_nao_informado` | `status_construcao_pronto_para_morar` |
| +0.69 | `suites` | `banheiros` |
| +0.69 | `suites` | `garagens` |
| +0.69 | `com_salao_de_festas` | `com_salao_de_jogos` |
| +0.69 | `com_janelas_em_aluminio` | `com_tanque_de_lavar_roupa` |
| +0.68 | `com_playground` | `com_salao_de_jogos` |
| +0.68 | `preco_venda` | `garagens` |
| -0.68 | `com_wc_social` | `status_construcao_nao_informado` |

## Atributos de baixa informação (one-hot com <1% ou >99%)

| frequência | atributo | sugestão |
|---:|---|---|
| 99.578% | `tipo_unidade_apartamento_tipo` | candidato a descarte (quase constante) |
