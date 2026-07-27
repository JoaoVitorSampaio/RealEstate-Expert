# Document 05 — Data & Ingestion

> **RealEstate Expert** — Specification, Phase 5
> **Depends on:** Documents 00–04
> **Rule for the agent:** Specifies the seed datasets, their provenance, and the ingestion pipeline. Implemented in Prompt 05 (CSV loader — nothing else).
> **Amended 2026-07-26 per [ADR-009](adr/ADR-009-real-scraped-property-data.md):** seed **properties (and their amenities) are real scraped listings** (chavesnamao, dated snapshot), not fictional; `neighborhood.avg_price_m2_sale` is **derived** from those real prices. The enrichment layer (indices, POIs, financing, personas, condominiums, builders) remains curated. Changes are marked ⟶ inline below.

---

## 1. Deliverables

```
data/
├── SOURCES.md                 # provenance of every dataset (requirement R5)
├── csv/
│   ├── cities.csv
│   ├── neighborhoods.csv
│   ├── properties.csv
│   ├── condominiums.csv
│   ├── builders.csv
│   ├── amenities.csv
│   ├── pois_schools.csv
│   ├── pois_hospitals.csv
│   ├── pois_malls.csv
│   ├── pois_parks.csv
│   ├── pois_beaches.csv
│   ├── pois_universities.csv
│   ├── pois_buslines.csv
│   ├── financing_programs.csv
│   ├── banks.csv
│   ├── profiles.csv
│   ├── rel_near.csv
│   ├── rel_amenities.csv        # property/condominium → amenity
│   ├── rel_accepts.csv          # property → financing program
│   ├── rel_offered_by.csv       # program → bank
│   ├── rel_served_by.csv        # neighborhood → bus line
│   └── rel_profiles.csv         # profile → neighborhood/property edges
└── documents/                   # PDF/MD base for RAG (Doc 07)
app/services/ingestion_service.py   # Python loader (mirror of load.cypher)
```

⟶ **Property source (ADR-009):** `properties.csv`, `amenities.csv`, `rel_amenities.csv` and the `avg_price_m2_sale` column of `neighborhoods.csv` are produced by `scrap/src/scrapping/normalize_to_csv.py` from a dated raw snapshot (`scrap/imoveis_joao_pessoa.json`, gitignored). The scraper/normalizer is a one-off curation tool **outside** the runtime; the committed CSVs are the reproducible seed (R4).

Two reproducible loading paths must exist and produce identical graphs:
1. **Framework-free**: `graph/load.cypher` via `mgconsole` (`make seed`).
2. **Application path**: `IngestionService.seed_graph()` (used by tests; validates row counts and referential integrity, reporting a summary).

---

## 2. Data provenance (`data/SOURCES.md` — requirement R5)

Dataset is **mixed**: properties are **real scraped listings**, the enrichment layer is **curated/fictional but realistic**, all contextualized in João Pessoa. Every CSV gets a provenance entry (full detail in `data/SOURCES.md`):

| Data | Source strategy |
|---|---|
| Neighborhood names, city | Real (public knowledge / IBGE district list) |
| Neighborhood quality indices (security, mobility, infrastructure, appreciation) | **Curated estimates by the team**, informed by public references (e.g., proxy from listing portals' public aggregate pages, SSP-PB public statistics); explicitly labeled as fictional-for-academic-use |
| ⟶ Neighborhood `avg_price_m2_sale` | **Derived** — median of `price_sale / area_m2` over the real listings in the neighborhood (ADR-009) |
| POIs (UFPB, hospitals, malls, beaches, parks, bus lines) | Real entities, names from public sources (Wikidata / OpenStreetMap); coordinates optional |
| ⟶ Properties (+ their amenities) | **Real** — scraped from chavesnamao (dated snapshot), normalized to the headers below; location aggregated to neighborhood level, no URL/contact republished (ADR-009, `SOURCES.md` §4) |
| Condominiums, builders | **Curated** (not reliably present in the scrape), realistic per neighborhood |
| `NEAR` distances | Estimated from real geography where POIs are real; threshold `distance_m <= 1500` |
| Financing programs (MCMV, SBPE) | Real program parameters simplified from official Caixa/Gov.br public pages (values snapshot-dated in SOURCES.md) |

**Internal consistency rules** (enforced by a validation step):
- ⟶ `neighborhood.avg_price_m2_sale` is **derived** from real `price_sale`/`area_m2` (was: a fabricated price from the index — rule retired for real properties per ADR-009);
- properties `ACCEPTS` MCMV only if `price_sale <= max_property_value`;
- every property has ≥ 1 `NEAR` edge and exactly 1 `LOCATED_IN`;
- coverage minimums of Doc 01 §6 satisfied.

---

## 3. CSV schemas (headers are normative)

### 3.1 Node files (one per label; columns = Doc 03 §2 properties)

`properties.csv`:
```
id,title,subtype,transaction,price_sale,price_rent,area_m2,bedrooms,bathrooms,parking_spots,iptu_year,condo_fee,pets_allowed,accepts_financing,year_built,floor,has_elevator,has_balcony,furnished,neighborhood,condominium,builder,built_year
```
- `subtype` ∈ {`Apartment`,`House`,`Land`} → secondary label;
- `neighborhood` (required), `condominium`/`builder` (optional) are **foreign keys by name**, turned into `LOCATED_IN`/`PART_OF`/`BUILT_BY` edges at load time (avoids separate edge files for 1..1 relations).

`neighborhoods.csv`:
```
name,city,security_index,mobility_index,infrastructure_index,avg_price_m2_sale,avg_price_m2_rent,appreciation_rate_yoy,population,profile_tags
```
`profile_tags` uses `;` as internal separator.

POI files: `name,lat,lon` + label-specific columns (`type,ideb_score` / `emergency,public` / `acronym` / `line_number,route_description`).

`financing_programs.csv`: `name,max_property_value,max_income,min_down_payment_pct,notes`
`profiles.csv`: `id,name,budget_max,transaction_goal,marital_status,has_children,children_ages,has_car,has_pet,works_remote,prefers_beach,preferred_type` (`children_ages` `;`-separated)

### 3.2 Edge files

`rel_near.csv`:
```
from_kind,from_key,to_label,to_key,distance_m,walk_minutes
```
`from_kind` ∈ {`property`,`neighborhood`}; `to_label` ∈ {School,Hospital,ShoppingMall,Park,Beach,University}; `to_key` = name (or acronym for University).

`rel_amenities.csv`: `owner_kind(property|condominium),owner_key,amenity_name`
`rel_accepts.csv`: `property_id,program_name`
`rel_offered_by.csv`: `program_name,bank_name`
`rel_served_by.csv`: `neighborhood,line_number`
`rel_profiles.csv`: `profile_id,rel_type(PREFERS_NEIGHBORHOOD|WORKS_IN|INTERESTED_IN),target_key,weight,created_at`

### 3.3 Encoding rules

UTF-8; `,` delimiter; booleans `true|false`; empty string = null; no thousands separators; prices in integer BRL.

---

## 4. Loader behavior (`IngestionService.seed_graph()`)

1. Read + validate every CSV against a Pydantic row model (fail fast with file/line/column in the error).
2. Load nodes with `MERGE` on unique key, `SET` attributes (idempotent).
3. Load edges; a missing endpoint is an **error**, never a silent skip.
4. Run post-load validation queries: uniqueness sanity, required-property nulls (Doc 03 §4 fallback), coverage minimums (Doc 01 §6), Doc 03 §8 traversal minimums.
5. Emit a summary report: nodes/edges per label/type, expected vs. loaded, validation results.

`load.cypher` mirrors steps 2–3 with `LOAD CSV FROM "/data/csv/…"` and ends with the validation queries as `RETURN` statements.

---

## 5. Demo personas (loaded into `profiles.csv`)

| id | Persona | Purpose in demo |
|---|---|---|
| `user-ana` | Casal sem filhos, trabalha no Centro, aluguel, budget 2500, sem pet | commute rule (Q5) |
| `user-bruno` | Família, 2 filhos pequenos, compra, budget 450k, carro, pet | family + pet + financing rules |
| `user-carla` | Investidora, budget 700k, foco valorização, prefere praia | investment rule (Q4) |

---

## 6. Document base (input to Doc 07)

`data/documents/` seeded with short, legally-safe artifacts (team-written summaries and public-domain/official excerpts, provenance in SOURCES.md):

| File | Content | Used by intents |
|---|---|---|
| `mcmv_regras.md` | summarized MCMV rules (faixas, limites, subsídios) | financing |
| `sbpe_regras.md` | summarized SBPE financing rules | financing |
| `lei_inquilinato_resumo.md` | key articles summary (Lei 8.245/91): reajuste, garantias, rescisão | rental/legal |
| `regulamento_condominio_exemplo.md` | fictional condo bylaws (pets, mudanças, áreas comuns) | condominium rules |
| `plano_diretor_trechos.md` | zoning excerpts relevant to appreciation narrative | investment |
| `checklist_documentacao_compra.md` | documents to verify before buying | purchase guidance |

Markdown preferred over PDF for the seed base (clean chunking); the pipeline must nonetheless support PDF (Doc 07).

---

**End of Document 05. Next: Document 06 (GraphRAG).**
