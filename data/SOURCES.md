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
| `neighborhoods.csv` → security/mobility/infrastructure indices, `appreciation_rate_yoy`, `avg_price_m2_rent`, `population`, `profile_tags` | **To curate** | Left empty. Curated estimates by the team, informed by public references (SSP-PB stats, listing-portal aggregates, IBGE); to be labeled fictional-for-academic-use when filled. |
| `amenities.csv` | **Real → controlled** | Distinct amenities observed in listings, mapped to the controlled vocabulary of Doc 01 §3.9 (see §3 below). |
| `rel_amenities.csv` | **Real** | `property → amenity` edges from listing amenity blocks (mapped tokens only). |
| `condominiums.csv`, `builders.csv` | **To curate** | Not reliably present in the scrape; curated. |
| `pois_*.csv` + `rel_near.csv` | **To curate** | Real entities (UFPB, hospitals, malls, beaches, parks, bus lines) from public sources (Wikidata/OpenStreetMap); `NEAR` distances estimated during curation with threshold `distance_m <= 1500`. |
| `financing_programs.csv`, `banks.csv`, `rel_accepts.csv`, `rel_offered_by.csv` | **To curate** | Real program parameters (MCMV, SBPE) simplified from official Caixa/Gov.br public pages, snapshot-dated when added. |
| `profiles.csv`, `rel_profiles.csv` | **To curate** | The three demo personas of Doc 05 §5 (`user-ana`, `user-bruno`, `user-carla`). |
| `data/documents/*.md` | **To curate** | The six RAG seed documents of Doc 05 §6 — team-written summaries / public-domain excerpts. |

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

- **Thin neighborhoods** (single listing) have an unreliable `avg_price_m2_sale` median — e.g. Ernâni Sátiro, Jardim Veneza. Top up or flag during curation.
- Some `title` values are marketing blobs; `bathrooms` occasionally under-reports (suites not counted). The free-text fallback (§2.1) mitigates but does not eliminate this — it only fills fields left entirely blank, never corrects an under-counted structured value.
- `iptu_year`, `condo_fee`, `year_built`, `floor`, `condominium`, `builder`, `accepts_financing` are empty for scraped properties — populated by curation (`accepts_financing` follows Doc 01 §5 rule 4: `price_sale <= program.max_property_value`).
