# Data Sources & Provenance (requirement R5)

> Provenance of every seed dataset in `data/`. Governed by [ADR-009](../docs/adr/ADR-009-real-scraped-property-data.md) (real scraped listings as the property base, curated enrichment on top) and Doc 05 §2. Each dataset is labeled **Real**, **Derived** (computed from real data), **Curated** (team-authored, fictional-but-realistic), or **To curate** (not yet populated).

## 1. Snapshot

| Field | Value |
|---|---|
| Property source | [chavesnamao.com.br](https://www.chavesnamao.com.br) — public sale listings, João Pessoa/PB |
| Collection method | `scrap/` scraper (sitemap → Playwright render → parse); one-off, **not** in the runtime seed path |
| Snapshot date | **2026-07-26** |
| Records collected | 100 apartments (of a 962-link pool) |
| Reproducibility (R4) | The committed `data/csv/*.csv` is the reproducible seed; the live site is never re-scraped by `make seed`. |

## 2. Provenance per dataset

| Dataset | Status | Source strategy |
|---|---|---|
| `cities.csv` | Real | João Pessoa/PB (public knowledge). |
| `properties.csv` | **Real** | Scraped listings, normalized to Doc 05 §3 headers. `id` = portal listing id (`prop-<id>`); `neighborhood` parsed from the listing URL slug; booleans (`pets_allowed`, `has_elevator`, `has_balcony`, `furnished`) inferred from amenities + description keywords. Structured attributes left blank by the advertiser (`bedrooms`, `bathrooms`, `area_m2`, `parking_spots`, `suites`, `area_total`) are backfilled from the free-text description by a deterministic fallback — still advertiser-provided (**Real**), just from another field of the same listing (see §2.1). |
| `neighborhoods.csv` → `avg_price_m2_sale` | **Derived** | Median of `price_sale / area_m2` over the real listings in that neighborhood (inverts Doc 05 §2's fabricated-price rule — see ADR-009). |
| `neighborhoods.csv` → security/mobility/infrastructure indices, `appreciation_rate_yoy`, `avg_price_m2_rent`, `population`, `profile_tags` | **Curated** | Team estimates, fictional-for-academic-use, informed by public references (SSP-PB stats, listing-portal aggregates, IBGE) and kept **coherent with the derived `avg_price_m2_sale`** (nobler/beach neighborhoods → higher indices; expansion vectors → higher `appreciation_rate_yoy` from a low base). |
| `neighborhoods.csv` → `Centro` row (all columns) | **Curated** | `Centro` is a real João Pessoa district but has **no scraped listing**, so its `avg_price_m2_sale` and indices are curated (not derived). Added because persona `user-ana` `WORKS_IN Centro` (Doc 05 §5, normative) and the loader requires the endpoint to exist. |
| `properties.csv` → `accepts_financing` | **Derived** | Computed from the `ACCEPTS` edges (Doc 01 §5 rule 4): `true` iff `price_sale <= program.max_property_value` for MCMV (≤350k) or SBPE (≤1.5M); `false` for the >1.5M high-end units. Kept consistent with `rel_accepts.csv`. |
| `properties.csv` → `price_rent` + `transaction=both` (subset of ~14 listings) | **Curated / Derived** | The scrape is sale-only, but demo traversals Q1 (rent near UFPB) and persona `user-ana` (rent) require rentals. A subset of real listings in UFPB/Centro-adjacent neighborhoods was enriched: `price_rent = round(area_m2 × neighborhood.avg_price_m2_rent)` and `transaction` flipped `sale → both`. All other real property columns are untouched. Trade-off recorded per ADR-009 (enrichment layer over the real base). |
| `amenities.csv` | **Real → controlled** | Distinct amenities observed in listings, mapped to the controlled vocabulary of Doc 01 §3.9 (see §3 below). |
| `rel_amenities.csv` | **Real + Curated** | Existing `property → amenity` edges are **Real** (listing amenity blocks, mapped tokens). Appended `condominium → amenity` edges are **Curated** (the curated condominiums below), enabling amenity inheritance (`PART_OF → HAS_AMENITY`, e.g. `gym`). |
| `condominiums.csv`, `builders.csv` | **Curated** | Not reliably present in the scrape; realistic team-authored entities. Some listings are linked to them via the optional `condominium`/`builder` name FKs in `properties.csv`. |
| `pois_schools/hospitals/malls/parks/beaches/universities/buslines.csv` + `rel_near.csv` + `rel_served_by.csv` | **Curated (real entities)** | Real João Pessoa entities (UFPB obligatory, plus IFPB/UNIPÊ, hospitals, malls, beaches, parks, bus lines); coordinates approximate. `NEAR` distances estimated with threshold `distance_m <= 1500` (asserted at neighborhood granularity and expanded to each listing, so **every property has ≥1 `NEAR`**). `rel_served_by` maps neighborhoods (incl. `Centro`) to bus lines. |
| `financing_programs.csv`, `banks.csv`, `rel_accepts.csv`, `rel_offered_by.csv` | **Curated** | Real program parameters (MCMV cap R$350k / income R$8k; SBPE cap R$1.5M / entry ~20%) simplified from official Caixa/Gov.br public pages, snapshot 2026-07. `rel_accepts` follows rule 4; `rel_offered_by` links programs to real banks. |
| `profiles.csv`, `rel_profiles.csv` | **Curated** | The three demo personas of Doc 05 §5 (`user-ana`, `user-bruno`, `user-carla`) and their `PREFERS_NEIGHBORHOOD`/`WORKS_IN`/`INTERESTED_IN` edges. |
| `data/documents/*.md` | **Curated** | The six RAG seed documents of Doc 05 §6 — team-written summaries / public-domain excerpts (`mcmv_regras`, `sbpe_regras`, `lei_inquilinato_resumo`, `regulamento_condominio_exemplo` [fictional], `plano_diretor_trechos`, `checklist_documentacao_compra`). |

## 2.1 Free-text fallback extraction (incomplete structured fields)

Many advertisers fill the structured fields poorly and put the real numbers only in the description prose. The normalizer runs a **second pass** (`scrap/src/scrapping/enrich_from_description.py`) that fills **only empty** core fields (`quartos`, `banheiros`, `area_util`, `garagens`) plus `suites`/`area_total` by parsing the free text.

- **Technique — deterministic regex/NLP**, not an LLM: reproducible, no API key/cost, auditable — the requirement for seed data. The extractor is pluggable (`Extractor = Callable[[str], dict[str, str]]`), so an LLM-based extractor can be swapped in later without touching the pipeline.
- **Conservative by design**: a value is written only when the text is unambiguous (a single agreeing count; a labeled or single unlabeled area). When in doubt it leaves the field empty — a null is preferable to a wrong number feeding the Knowledge Graph.
- **Never overwrites** a value already present; each backfilled field is recorded per-record in `_enriched_fields` for auditability.
- **This snapshot**: core fields were already 100% present in the portal's structured blocks, so no core value was overridden; the fallback recovered **6 `suites`** from prose. Its value is chiefly forward-looking — larger/future scrapes with sparser structured data recover automatically.

## 3. Amenity controlled-vocabulary mapping (Doc 01 §3.9, extended)

Raw Portuguese tokens from listings → controlled `:Amenity` names. Only tokens in this table become nodes; room/finish tokens are dropped; a few map to `:Property` booleans instead. The extension of Doc 01 §3.9's example list is a curation decision recorded in ADR-009.

| Controlled `:Amenity` (category) | Raw PT tokens mapped |
|---|---|
| `pool` (leisure) | piscina, piscina infantil |
| `gym` (leisure) | academia |
| `playground` (leisure) | playground, brinquedoteca |
| `party_hall` (leisure) | salão de festas, salão multiuso, sala(s) de convenções |
| `game_room` (leisure) | salão de jogos |
| `bbq_area` (leisure) | churrasqueira (e variantes coletivas) |
| `gourmet_area` (leisure) | espaço gourmet, varanda gourmet, cozinha gourmet |
| `sauna` (leisure) | sauna |
| `sports_court` (leisure) | quadra de esporte |
| `cinema` (leisure) | cinema |
| `spa` (leisure) | spa, sala de massagem, hidromassagem |
| `wine_cellar` (leisure) | adega |
| `sea_view` (view) | vista para o mar |
| `security_24h` (security) | portaria 24h, segurança 24h/monitorada, sistema de câmeras, circuito interno de tv, alarme, portão eletrônico |
| `concierge` (security) | portaria, guarita |
| `bike_rack` (convenience) | bicicletário |
| `coworking` (convenience) | coworking, escritório |
| `laundry` (convenience) | lavanderia (compartilhada) |
| `generator` (convenience) | gerador de energia |
| `air_conditioning` (convenience) | ar condicionado (e infraestrutura/climatizado) |
| `intercom` (convenience) | interfone |
| **→ `:Property` boolean, not a node** | elevador(es) → `has_elevator`; mobiliado → `furnished`; aceita pet/animais, área para pets → `pets_allowed`; sacada, varanda → `has_balcony` |
| **→ dropped** (room/finish, not an amenity) | área de serviço, cozinha, sala de jantar/estar, lavabo, closet, despensa, depósito, piso de cerâmica/porcelanato, teto em gesso, condomínio fechado, hall decorado, etc. |

## 4. Anonymization & legal note

- Only **structured attributes** are stored. Listing **URLs and any broker/contact information are not republished** as graph data.
- Location is aggregated to **neighborhood level** — no street name or number is loaded (the scrape's street-level address is discarded in favor of the neighborhood slug).
- Use is **academic and non-commercial**; the dataset is a dated snapshot, not a live mirror.

## 5. Known data-quality caveats (curation backlog)

- **Thin neighborhoods** (single listing) have an unreliable `avg_price_m2_sale` median — e.g. Ernâni Sátiro, Jardim Veneza, Cristo Redentor, Jardim São Paulo, Torre, Planalto Boa Esperança. **Flagged** here; the derived `avg_price_m2_sale` is left as-is (real signal, however sparse) and curated indices give them normal, coherent values so traversals still resolve.
- Some `title` values are marketing blobs; `bathrooms` occasionally under-reports (suites not counted). The free-text fallback (§2.1) mitigates but does not eliminate this — it only fills fields left entirely blank, never corrects an under-counted structured value.
- `iptu_year`, `condo_fee`, `year_built`, `floor` remain empty for scraped properties (not curated in S1). `accepts_financing` is now **populated** for all 100 (rule 4, see §2). `condominium`/`builder` are populated **only** for the handful of listings intentionally linked to curated condominiums/builders; the rest stay empty. `price_rent`/`transaction` were enriched for a ~14-listing rent subset (see §2).
