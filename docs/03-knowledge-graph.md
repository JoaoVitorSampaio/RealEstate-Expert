# Document 03 — Knowledge Graph Specification (Memgraph / Cypher)

> **RealEstate Expert** — Specification, Phase 3
> **Depends on:** Documents 00, 01, 02
> **Rule for the agent:** This document **specifies** the graph. The `.cypher` files are written in a later phase (Prompt 03) — here we only define what they must contain.

---

## 1. Deliverables this document specifies

```
graph/
├── schema.cypher        # reference: labels, rel types, property keys (as comments + no-op patterns)
├── constraints.cypher   # uniqueness + existence constraints
├── indexes.cypher       # label/property indexes
└── load.cypher          # idempotent LOAD CSV ingestion (reproducible — requirement R4)
```

All four must run cleanly, **in this order**, on a fresh `memgraph/memgraph` container, and be **idempotent** (safe to re-run).

---

## 2. Node Labels and Properties (normative)

Types below use Cypher/Bolt types. `req` = required at load time (also enforced by existence constraints where supported).

### 2.1 `:Property` (+ secondary label `:Apartment` | `:House` | `:Land`)

| property | type | req |
|---|---|---|
| `id` | String | ✔ unique |
| `title` | String | ✔ |
| `transaction` | String (`sale`\|`rent`\|`both`) | ✔ |
| `price_sale` | Integer | — |
| `price_rent` | Integer | — |
| `area_m2` | Float | ✔ |
| `bedrooms` | Integer | ✔ |
| `bathrooms` | Integer | ✔ |
| `parking_spots` | Integer | ✔ |
| `iptu_year` | Integer | — |
| `condo_fee` | Integer | — |
| `pets_allowed` | Boolean | ✔ |
| `accepts_financing` | Boolean | ✔ |
| `year_built` | Integer | — |
| `floor` | Integer | — |
| `has_elevator` | Boolean | — |
| `has_balcony` | Boolean | — |
| `furnished` | Boolean | — |

### 2.2 `:Neighborhood`

`name` (String, unique ✔), `security_index` (Float ✔), `mobility_index` (Float ✔), `infrastructure_index` (Float ✔), `avg_price_m2_sale` (Integer ✔), `avg_price_m2_rent` (Float —), `appreciation_rate_yoy` (Float ✔), `population` (Integer —), `profile_tags` (List<String> —).

### 2.3 `:City`

`name` (String, unique ✔), `state` (String ✔).

### 2.4 `:Condominium`

`name` (String, unique ✔), `security_24h` (Boolean ✔), `gated` (Boolean ✔).

### 2.5 `:Builder`

`name` (String, unique ✔), `segment` (String: `economic`|`standard`|`high_end` ✔), `reputation_score` (Float ✔).

### 2.6 POI labels

Common: `name` (String, unique per label ✔), `lat`/`lon` (Float —).

- `:School` → `type` (`public`|`private` ✔), `ideb_score` (Float —)
- `:Hospital` → `emergency` (Boolean ✔), `public` (Boolean ✔)
- `:ShoppingMall`
- `:Park`
- `:Beach`
- `:University` → `acronym` (String, unique ✔)
- `:BusLine` → `line_number` (String, unique ✔), `route_description` (String —)

### 2.7 `:FinancingProgram`

`name` (String, unique ✔), `max_property_value` (Integer ✔), `max_income` (Integer —), `min_down_payment_pct` (Float —), `notes` (String —).

### 2.8 `:Bank`

`name` (String, unique ✔).

### 2.9 `:Amenity`

`name` (String, unique ✔ — controlled vocabulary, Doc 01 §3.9), `category` (String ✔).

### 2.10 `:UserProfile`

`id` (String, unique ✔), `name` (String ✔), `budget_max` (Integer ✔), `transaction_goal` (String ✔), `marital_status` (String —), `has_children` (Boolean ✔), `children_ages` (List<Integer> —), `has_car` (Boolean —), `has_pet` (Boolean ✔), `works_remote` (Boolean —), `prefers_beach` (Boolean —), `preferred_type` (String —).

---

## 3. Relationship Types (normative)

| Type | From → To | Rel. properties |
|---|---|---|
| `LOCATED_IN` | Property → Neighborhood; Condominium → Neighborhood | — |
| `BELONGS_TO` | Neighborhood → City | — |
| `PART_OF` | Property → Condominium | — |
| `BUILT_BY` | Property → Builder | `year` (Integer —) |
| `HAS_AMENITY` | Property → Amenity; Condominium → Amenity | — |
| `NEAR` | Property → {School, Hospital, ShoppingMall, Park, Beach, University}; Neighborhood → {Beach, University} | `distance_m` (Integer ✔), `walk_minutes` (Integer —) |
| `SERVED_BY` | Neighborhood → BusLine | — |
| `ACCEPTS` | Property → FinancingProgram | — |
| `OFFERED_BY` | FinancingProgram → Bank | — |
| `PREFERS_NEIGHBORHOOD` | UserProfile → Neighborhood | `weight` (Float ✔) |
| `WORKS_IN` | UserProfile → Neighborhood | — |
| `INTERESTED_IN` | UserProfile → Property | `created_at` (String ISO-8601 —) |

Declared-only in v1 (future ML seam, not loaded): `USES_FEATURE` (MLModel → FeatureName), `EXPLAINED_BY` (Property → Explanation).

**Modeling rules:**
1. `NEAR` edges are only asserted when `distance_m <= 1500` (curation threshold — documented in `data/SOURCES.md`).
2. Amenity inheritance is by traversal (`PART_OF` → `HAS_AMENITY`), never duplicated on the property.
3. No inverse edges are stored; queries traverse in both directions.

---

## 4. Constraints (`constraints.cypher` must create)

Uniqueness:
```
CREATE CONSTRAINT ON (p:Property) ASSERT p.id IS UNIQUE;
CREATE CONSTRAINT ON (n:Neighborhood) ASSERT n.name IS UNIQUE;
CREATE CONSTRAINT ON (c:City) ASSERT c.name IS UNIQUE;
CREATE CONSTRAINT ON (c:Condominium) ASSERT c.name IS UNIQUE;
CREATE CONSTRAINT ON (b:Builder) ASSERT b.name IS UNIQUE;
CREATE CONSTRAINT ON (s:School) ASSERT s.name IS UNIQUE;
CREATE CONSTRAINT ON (h:Hospital) ASSERT h.name IS UNIQUE;
CREATE CONSTRAINT ON (m:ShoppingMall) ASSERT m.name IS UNIQUE;
CREATE CONSTRAINT ON (pk:Park) ASSERT pk.name IS UNIQUE;
CREATE CONSTRAINT ON (be:Beach) ASSERT be.name IS UNIQUE;
CREATE CONSTRAINT ON (u:University) ASSERT u.acronym IS UNIQUE;
CREATE CONSTRAINT ON (bl:BusLine) ASSERT bl.line_number IS UNIQUE;
CREATE CONSTRAINT ON (f:FinancingProgram) ASSERT f.name IS UNIQUE;
CREATE CONSTRAINT ON (bk:Bank) ASSERT bk.name IS UNIQUE;
CREATE CONSTRAINT ON (a:Amenity) ASSERT a.name IS UNIQUE;
CREATE CONSTRAINT ON (up:UserProfile) ASSERT up.id IS UNIQUE;
```

Existence (where Memgraph version supports `ASSERT EXISTS`; otherwise enforced by the loader + a validation query):
```
CREATE CONSTRAINT ON (p:Property) ASSERT EXISTS (p.title);
CREATE CONSTRAINT ON (p:Property) ASSERT EXISTS (p.transaction);
CREATE CONSTRAINT ON (n:Neighborhood) ASSERT EXISTS (n.security_index);
```

> Implementation note for Prompt 03: verify constraint syntax against the pinned Memgraph version; if existence constraints are unavailable, `load.cypher` must end with validation queries that `RETURN` offending nodes (expected: zero rows).

## 5. Indexes (`indexes.cypher` must create)

```
CREATE INDEX ON :Property(id);
CREATE INDEX ON :Property(transaction);
CREATE INDEX ON :Property(price_sale);
CREATE INDEX ON :Property(price_rent);
CREATE INDEX ON :Property(bedrooms);
CREATE INDEX ON :Property(pets_allowed);
CREATE INDEX ON :Neighborhood(name);
CREATE INDEX ON :Amenity(name);
CREATE INDEX ON :FinancingProgram(name);
CREATE INDEX ON :University(acronym);
```

---

## 6. Ingestion (`load.cypher` — requirement R4)

- Input: `data/csv/*.csv` (schema defined in Doc 05): `neighborhoods.csv`, `properties.csv`, `condominiums.csv`, `builders.csv`, `pois_*.csv`, `amenities.csv`, `financing.csv`, `banks.csv`, `profiles.csv`, and edge files `rel_near.csv`, `rel_amenities.csv`, `rel_accepts.csv`, `rel_profiles.csv`.
- Every statement uses `MERGE` on the unique key (idempotency), then `SET` for attributes.
- Node files load before edge files; edges `MATCH` both ends and fail loudly (a final count-check block compares expected vs. loaded counts).
- Runnable via `make seed` → executes the four files in order through `mgconsole` (or the Python loader of Doc 05 — both must exist; `load.cypher` is the framework-free reproducibility path).

---

## 7. Reference Cypher Queries (documentation + traversal-template seeds)

**Q1 — Rent near UFPB within budget:**
```
MATCH (p:Property)-[n:NEAR]->(u:University {acronym:'UFPB'})
WHERE p.transaction IN ['rent','both'] AND p.price_rent <= $budget
OPTIONAL MATCH (p)-[:LOCATED_IN]->(b:Neighborhood)
RETURN p, n.distance_m AS distance_m, b
ORDER BY p.price_rent ASC LIMIT 10;
```

**Q2 — Family with small children (rule 1, Doc 01 §5):**
```
MATCH (p:Property)-[:LOCATED_IN]->(b:Neighborhood)
WHERE b.security_index >= 7
MATCH (p)-[:NEAR]->(s:School)
MATCH (p)-[:NEAR]->(h:Hospital)
OPTIONAL MATCH (p)-[:NEAR]->(pk:Park)
RETURN p, b, collect(DISTINCT s) AS schools, collect(DISTINCT h) AS hospitals,
       collect(DISTINCT pk) AS parks
ORDER BY b.security_index DESC LIMIT 10;
```

**Q3 — Amenity with condominium inheritance ("perto da UFPB, com academia, aceita financiamento"):**
```
MATCH (p:Property)-[:NEAR]->(:University {acronym:'UFPB'})
MATCH (p)-[:ACCEPTS]->(f:FinancingProgram)
MATCH (p)-[:PART_OF|HAS_AMENITY*1..2]->(a:Amenity {name:'gym'})
RETURN p, f, a LIMIT 10;
```

**Q4 — Investment comparison between two neighborhoods:**
```
MATCH (b:Neighborhood) WHERE b.name IN [$bairroA, $bairroB]
OPTIONAL MATCH (p:Property)-[:LOCATED_IN]->(b)
RETURN b.name, b.appreciation_rate_yoy, b.avg_price_m2_sale,
       b.infrastructure_index, b.security_index, count(p) AS listings
ORDER BY b.appreciation_rate_yoy DESC;
```

**Q5 — Profile-driven recommendation (client inside the graph):**
```
MATCH (u:UserProfile {id:$profile_id})
OPTIONAL MATCH (u)-[:WORKS_IN]->(w:Neighborhood)
MATCH (p:Property)-[:LOCATED_IN]->(b:Neighborhood)
WHERE ( (u.transaction_goal = 'rent' AND p.price_rent <= u.budget_max)
     OR (u.transaction_goal IN ['buy','invest'] AND p.price_sale <= u.budget_max) )
  AND (u.has_pet = false OR p.pets_allowed = true)
OPTIONAL MATCH (b)-[:SERVED_BY]->(bus:BusLine)<-[:SERVED_BY]-(w)
RETURN p, b, w, collect(DISTINCT bus) AS shared_bus_lines
ORDER BY b.security_index DESC LIMIT 10;
```

**Q6 — Financing chain (feeds the RAG branch):**
```
MATCH (p:Property {id:$property_id})-[:ACCEPTS]->(f:FinancingProgram)-[:OFFERED_BY]->(bk:Bank)
RETURN p, f, bk;
```

**Q7 — "Pets + parks":**
```
MATCH (p:Property {pets_allowed:true})-[n:NEAR]->(pk:Park)
RETURN p, pk, n.distance_m ORDER BY n.distance_m ASC LIMIT 10;
```

---

## 8. Question → Traversal Coverage Map (requirement R3)

| Demo question (PT) | Traversal template | Min. results |
|---|---|---|
| "Quero morar perto da UFPB gastando até R$ 2.000" | Q1 | ≥ 2 |
| "Tenho filhos pequenos. Qual bairro seria melhor?" | Q2 (grouped by neighborhood) | ≥ 2 bairros |
| "Quais imóveis aceitam Minha Casa Minha Vida?" | Q6 variant (program name) | ≥ 3 |
| "Perto da UFPB com academia e financiamento" | Q3 | ≥ 2 |
| "Vale mais a pena investir no Bairro A ou B?" | Q4 | 2 bairros |
| "Melhor custo-benefício para quem trabalha no centro" | Q5 (profile with `WORKS_IN` Centro) | ≥ 2 |
| "Permitem pets e ficam próximos a parques" | Q7 | ≥ 2 |

A pytest coverage test (Doc 11) runs each template against the seeded graph and asserts the minimum result counts — guaranteeing the live demo cannot return empty.

## 9. GraphRAG contract (consumed by Doc 06)

- The retriever may only execute **read** queries (`MATCH`/`OPTIONAL MATCH`/`RETURN`/`WHERE`/`ORDER BY`/`LIMIT`/`WITH`/`UNWIND`); any other clause is rejected by the validator.
- Every generated query must reference only the labels, relationship types and properties listed in §2–§3 (schema whitelist from `SchemaService`).
- Every query gets `LIMIT $CYPHER_ROW_LIMIT` (default 25) appended if absent.
- The retriever returns, besides rows: the **exact Cypher executed** and the **paths** (sequences node→rel→node) — these feed the "Entidades utilizadas / Relacionamentos utilizados / Caminho no grafo" section of the answer.

---

**End of Document 03. The `.cypher` files themselves are written in Prompt 03. Next: Document 04 (Database/Docker).**
