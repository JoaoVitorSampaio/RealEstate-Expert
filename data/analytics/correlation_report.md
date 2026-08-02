# T4 — Correlação & seleção de atributos

> EDA de curadoria (não é modelo preditivo). Fontes: chavesnamão + zapimóveis.

- Base: **16162** anúncios × **101** colunas.
- Dedup por assinatura física **aproximada** `['_bairro', 'area_util', 'quartos', 'banheiros', 'garagens']`: 7050 imóveis (super-mescla — 2442 grupos / 11554 anúncios). ⚠️ Assinatura exata pendente do `dataset.py` do autor (~14.9k esperados).
- Correlação calculada na **base completa** (o dedup aproximado distorceria mais que os ~8-15% de duplicatas). Refazer na base deduplicada quando o `dataset.py` chegar.

## Pares redundantes (|r| ≥ 0.8)

_Nenhum par acima do limiar._

## Top 15 correlações mais fortes (sinal geral)

| r | atributo A | atributo B |
|---:|---|---|
| -0.75 | `posicao_solar_nao_informado` | `posicao_solar_nascente` |
| +0.74 | `preco_venda` | `area_util` |
| +0.73 | `com_piscina` | `com_churrasqueira` |
| -0.73 | `origem_anuncio_chaves_na_mao` | `origem_anuncio_zapimoveis` |
| +0.70 | `com_teto_em_gesso` | `com_tanque_de_lavar_roupa` |
| +0.70 | `com_academia` | `com_salao_de_festas` |
| +0.70 | `suites` | `banheiros` |
| +0.70 | `preco_venda` | `garagens` |
| -0.69 | `status_construcao_nao_informado` | `status_construcao_pronto_para_morar` |
| +0.69 | `suites` | `garagens` |
| +0.69 | `area_util` | `garagens` |
| -0.69 | `com_wc_social` | `status_construcao_nao_informado` |
| +0.69 | `com_salao_de_festas` | `com_salao_de_jogos` |
| +0.68 | `com_janelas_em_aluminio` | `com_tanque_de_lavar_roupa` |
| +0.68 | `com_playground` | `com_salao_de_jogos` |

## Atributos de baixa informação (one-hot com <1% ou >99%)

| frequência | atributo | sugestão |
|---:|---|---|
| 99.623% | `tipo_unidade_apartamento_tipo` | candidato a descarte (quase constante) |
