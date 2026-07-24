# Document 01 — Domain Model

> **RealEstate Expert** — Specification, Phase 1
> **Depends on:** Document 00
> **Rule for the agent:** This document teaches the domain. **No code in this phase.**

---

## 1. Domain Statement

The system models the knowledge an experienced realtor in João Pessoa (PB, Brazil) uses to **recommend, compare and justify** residential real estate decisions: properties and their characteristics, neighborhoods and their quality indices, urban infrastructure (schools, hospitals, malls, parks, beaches, universities, transportation), builders, condominiums, financing programs and banks, and the client's own profile and preferences.

The core insight: a recommendation is **a path through relationships**, not a row filter. "Best neighborhood for a family with small kids" is answered by traversing `Client → preferences → Neighborhood → nearby Schools/Hospitals/Parks → security index → compatible Properties` — and the traversal itself becomes the explanation.

---

## 2. Ubiquitous Language (PT ↔ EN)

Code, graph labels and relationship types use **English**. UI, answers and the academic report use **Portuguese**. This table is normative.

| Português (domínio) | English (graph/code) |
|---|---|
| Imóvel | `Property` |
| Apartamento | `Apartment` (label added alongside `Property`) |
| Casa | `House` (label added alongside `Property`) |
| Terreno | `Land` (label added alongside `Property`) |
| Bairro | `Neighborhood` |
| Cidade | `City` |
| Condomínio | `Condominium` |
| Construtora | `Builder` |
| Escola | `School` |
| Hospital | `Hospital` |
| Shopping | `ShoppingMall` |
| Parque / Praça | `Park` |
| Praia | `Beach` |
| Universidade | `University` |
| Ponto/linha de ônibus | `BusLine` |
| Programa de financiamento | `FinancingProgram` |
| Banco | `Bank` |
| Comodidade (piscina, academia…) | `Amenity` |
| Perfil do cliente | `UserProfile` |

---

## 3. Entities

### 3.1 `Property` (central entity)

A residential unit offered for **sale** and/or **rent**. Subtype expressed as an **additional label**: `:Property:Apartment`, `:Property:House`, `:Property:Land`.

Properties (attributes):

| Attribute | Type | Notes |
|---|---|---|
| `id` | string | unique, e.g. `prop-001` |
| `title` | string | human-readable listing title |
| `transaction` | enum | `sale` \| `rent` \| `both` |
| `price_sale` | int (BRL) | nullable |
| `price_rent` | int (BRL/month) | nullable |
| `area_m2` | float | |
| `bedrooms` | int | |
| `bathrooms` | int | |
| `parking_spots` | int | |
| `iptu_year` | int (BRL) | annual property tax |
| `condo_fee` | int (BRL/month) | nullable |
| `pets_allowed` | boolean | |
| `accepts_financing` | boolean | redundant convenience flag; the authoritative fact is the `ACCEPTS` relationship |
| `year_built` | int | |
| `floor` | int | apartments only |
| `has_elevator` | boolean | apartments only |
| `has_balcony` | boolean | |
| `furnished` | boolean | |

### 3.2 `Neighborhood`

The knowledge-bearing entity for locality quality. Attributes:

| Attribute | Type | Notes |
|---|---|---|
| `name` | string | unique within city |
| `security_index` | float 0–10 | curated (source documented) |
| `mobility_index` | float 0–10 | transit + walkability |
| `infrastructure_index` | float 0–10 | commerce, services |
| `avg_price_m2_sale` | int (BRL) | |
| `avg_price_m2_rent` | float (BRL) | |
| `appreciation_rate_yoy` | float (%) | year-over-year valuation |
| `population` | int | |
| `profile_tags` | list<string> | e.g. `["familiar", "universitário", "praiano", "comercial"]` |

### 3.3 `City`

`name`, `state`. v1 contains only João Pessoa (multi-city ready).

### 3.4 `Condominium`

`name`, `security_24h` (bool), `gated` (bool), `condo_fee_range`. Amenities of the condominium are modeled via `HAS_AMENITY` (shared with `Property`).

### 3.5 `Builder`

`name`, `segment` (enum: `economic` | `standard` | `high_end`), `reputation_score` (0–10, curated).

### 3.6 Points of Interest (POI)

Common attributes: `name`, `lat`, `lon` (optional in v1; proximity is asserted, not computed).

- `School` — extra: `type` (`public`|`private`), `ideb_score` (float, nullable — IDEB is the Brazilian basic-education quality index).
- `Hospital` — extra: `emergency` (bool), `public` (bool).
- `ShoppingMall`
- `Park`
- `Beach`
- `University` — extra: `acronym` (e.g. `UFPB`).
- `BusLine` — extra: `line_number`, `route_description`.

### 3.7 `FinancingProgram`

`name` (e.g. `Minha Casa Minha Vida`, `SBPE`), `max_property_value` (BRL), `max_income` (BRL, nullable), `min_down_payment_pct` (float), `notes`.

### 3.8 `Bank`

`name` (e.g. Caixa, Banco do Brasil).

### 3.9 `Amenity`

Controlled vocabulary node (one node per amenity kind), e.g.: `pool`, `heated_pool`, `gym`, `playground`, `party_hall`, `bbq_area`, `sports_court`, `sauna`, `coworking`, `sea_view`, `security_24h`, `concierge`. Attribute: `name`, `category` (`leisure`|`security`|`convenience`|`view`).

Rationale: amenities as **nodes** (not booleans) let one traversal answer "which properties/condominiums have a gym" and support amenity-based similarity between properties.

### 3.10 `UserProfile` (the above-average differentiator)

The client is **inside the graph**, so recommendation = graph traversal from the client node.

| Attribute | Type |
|---|---|
| `id` | string |
| `name` | string |
| `budget_max` | int (BRL) |
| `transaction_goal` | enum `buy` \| `rent` \| `invest` |
| `marital_status` | enum |
| `has_children` | boolean |
| `children_ages` | list<int> |
| `has_car` | boolean |
| `has_pet` | boolean |
| `works_remote` | boolean |
| `prefers_beach` | boolean |

---

## 4. Relationships

Direction is normative. Cardinality noted as (min..max on each side).

### 4.1 Location and structure

| Relationship | From → To | Card. | Properties |
|---|---|---|---|
| `LOCATED_IN` | Property → Neighborhood | N..1 | — |
| `BELONGS_TO` | Neighborhood → City | N..1 | — |
| `PART_OF` | Property → Condominium | N..0..1 | — |
| `LOCATED_IN` | Condominium → Neighborhood | N..1 | — |
| `BUILT_BY` | Property → Builder | N..0..1 | `year` |

### 4.2 Characteristics

| Relationship | From → To | Properties |
|---|---|---|
| `HAS_AMENITY` | Property → Amenity | — |
| `HAS_AMENITY` | Condominium → Amenity | — |

A property "inherits" condominium amenities via 2-hop traversal `(:Property)-[:PART_OF]->(:Condominium)-[:HAS_AMENITY]->(:Amenity)` — this inheritance is a **query rule**, not duplicated data (documented in Doc 03).

### 4.3 Proximity (knowledge, not geometry)

| Relationship | From → To | Properties |
|---|---|---|
| `NEAR` | Property → School \| Hospital \| ShoppingMall \| Park \| Beach \| University | `distance_m` (int), `walk_minutes` (int, nullable) |
| `SERVED_BY` | Neighborhood → BusLine | — |
| `NEAR` | Neighborhood → Beach \| University | `distance_m` — coarse neighborhood-level proximity used when property-level edges are absent |

`NEAR` is asserted during curation with an explicit threshold (`distance_m <= 1500`). The threshold and sources go in `data/SOURCES.md` (requirement R5).

### 4.4 Financing

| Relationship | From → To | Properties |
|---|---|---|
| `ACCEPTS` | Property → FinancingProgram | — |
| `OFFERED_BY` | FinancingProgram → Bank | — |

### 4.5 Client (recommendation subgraph)

| Relationship | From → To | Properties |
|---|---|---|
| `PREFERS_NEIGHBORHOOD` | UserProfile → Neighborhood | `weight` (0–1) |
| `PREFERS_TYPE` | UserProfile → (label ref stored as property `type`) | — (v1: attribute `preferred_type` on UserProfile is acceptable) |
| `WORKS_IN` | UserProfile → Neighborhood | — |
| `INTERESTED_IN` | UserProfile → Property | `created_at` |

### 4.6 Explainability seam (future ML integration — modeled now, populated later)

| Relationship | From → To |
|---|---|
| `USES_FEATURE` | MLModel → FeatureName |
| `EXPLAINED_BY` | Property → Explanation |

These two are **declared in the schema documentation** but not loaded in v1; they guarantee the future price-model integration will not require remodeling (Doc 00 §6.4).

---

## 5. Domain Rules (symbolic knowledge the expert applies)

These rules are what makes it an *expert system* rather than a search box. They live in two places: (a) traversal templates (Doc 06), (b) the agent's reasoning contract (Doc 08).

1. **Family fit**: a property suits a family with small children when its neighborhood has `security_index >= 7` AND the property (or neighborhood) is `NEAR` at least one `School` and one `Hospital`; `Park` proximity strengthens the recommendation.
2. **Student/UFPB fit**: proximity `NEAR → University{acronym:'UFPB'}` with `distance_m <= 1500`, or neighborhood ∈ {Bancários, Castelo Branco, Jardim Cidade Universitária}; rent within budget.
3. **Investment fit**: neighborhood `appreciation_rate_yoy` above city average AND (`infrastructure_index >= 7` OR strong POI density); builder `reputation_score >= 7` strengthens it.
4. **Financing eligibility**: property `ACCEPTS → FinancingProgram` AND `price_sale <= program.max_property_value`. Document-RAG supplies the program's textual rules for the justification.
5. **Pet rule**: `pets_allowed = true`; `NEAR → Park` strengthens.
6. **Commute rule**: for `WORKS_IN` a neighborhood, prefer properties in the same or `SERVED_BY`-connected neighborhoods.
7. **Conflict rule**: when graph facts conflict with document text, **the Knowledge Graph wins** and the answer must state the divergence.
8. **Honesty rule**: if the traversal returns nothing, the system says the information was not found — it never generalizes.

---

## 6. Coverage Commitment (requirement R3)

The seed dataset must be large enough that every planned demo question has a non-trivial answer:

- ≥ 40 properties (mixed apartments/houses; sale and rent) across ≥ 8 neighborhoods of João Pessoa;
- ≥ 6 schools, ≥ 4 hospitals, ≥ 3 malls, ≥ 4 parks/squares, ≥ 3 beaches, UFPB + ≥ 1 other university, ≥ 6 bus lines;
- ≥ 5 condominiums, ≥ 5 builders, ≥ 12 amenity kinds, ≥ 2 financing programs, ≥ 2 banks, ≥ 3 user profiles (personas for the demo).

Every demo question in Doc 00 §3 must map to at least one traversal that returns ≥ 2 candidate answers (verified by a coverage test in Doc 11).

---

**End of Document 01. No code yet. Proceed to Document 02 (Architecture).**
