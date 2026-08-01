// Memgraph Version: 2.15+ (memgraph/memgraph-mage:2.15+)
// RealEstate Expert — Knowledge Graph Schema Specification
// Reference document for labels, properties, and relationship types.
// Source: docs/01-domain-model.md and docs/03-knowledge-graph.md
// Normative reference documentation (no writes performed).

// ============================================================================
// 1. NODE LABELS & PROPERTIES (NORMATIVE REFERENCE)
// ============================================================================

// ----------------------------------------------------------------------------
// 1.1 :Property (+ secondary labels :Apartment | :House | :Land)
// Central entity representing a real estate unit.
// Properties:
//   - id: String (required, unique) — e.g. "prop-001"
//   - title: String (required) — human-readable title
//   - transaction: String (required) — "sale" | "rent" | "both"
//   - price_sale: Integer (optional) — sale price in BRL
//   - price_rent: Integer (optional) — monthly rent in BRL
//   - area_m2: Float (required) — total area in m²
//   - bedrooms: Integer (required) — bedroom count
//   - bathrooms: Integer (required) — bathroom count
//   - parking_spots: Integer (required) — parking spot count
//   - iptu_year: Integer (optional) — annual IPTU tax in BRL
//   - condo_fee: Integer (optional) — monthly condominium fee in BRL
//   - pets_allowed: Boolean (required) — whether pets are allowed
//   - accepts_financing: Boolean (required) — convenience flag for financing
//   - year_built: Integer (optional) — construction year
//   - floor: Integer (optional) — floor number (apartments only)
//   - has_elevator: Boolean (optional) — elevator flag (apartments only)
//   - has_balcony: Boolean (optional) — balcony flag
//   - furnished: Boolean (optional) — furnished flag

// ----------------------------------------------------------------------------
// 1.2 :Neighborhood
// Locality quality and statistics entity.
// Properties:
//   - name: String (required, unique) — neighborhood name, e.g. "Cabo Branco"
//   - security_index: Float (required) — safety score 0.0 to 10.0
//   - mobility_index: Float (required) — transit/walkability score 0.0 to 10.0
//   - infrastructure_index: Float (required) — commerce/services score 0.0 to 10.0
//   - avg_price_m2_sale: Integer (required) — average sale price per m² in BRL
//   - avg_price_m2_rent: Float (optional) — average rent price per m² in BRL
//   - appreciation_rate_yoy: Float (required) — year-over-year appreciation rate (%)
//   - population: Integer (optional) — neighborhood population
//   - profile_tags: List<String> (optional) — e.g. ["familiar", "praiano"]

// ----------------------------------------------------------------------------
// 1.3 :City
// City entity.
// Properties:
//   - name: String (required, unique) — city name, e.g. "João Pessoa"
//   - state: String (required) — state abbreviation, e.g. "PB"

// ----------------------------------------------------------------------------
// 1.4 :Condominium
// Condominium complex entity.
// Properties:
//   - name: String (required, unique) — condominium name
//   - security_24h: Boolean (required) — 24h security service flag
//   - gated: Boolean (required) — gated community flag

// ----------------------------------------------------------------------------
// 1.5 :Builder
// Construction company / developer entity.
// Properties:
//   - name: String (required, unique) — builder name
//   - segment: String (required) — "economic" | "standard" | "high_end"
//   - reputation_score: Float (required) — score 0.0 to 10.0

// ----------------------------------------------------------------------------
// 1.6 Points of Interest (POI) Labels
// POI entities around properties and neighborhoods.
// Common Properties:
//   - name: String (required, unique per label)
//   - lat: Float (optional) — latitude
//   - lon: Float (optional) — longitude
//
// Labels:
//   - :School -> extra: type: String ("public" | "private"), ideb_score: Float (optional)
//   - :Hospital -> extra: emergency: Boolean, public: Boolean
//   - :ShoppingMall
//   - :Park
//   - :Beach
//   - :University -> extra: acronym: String (required, unique)
//   - :BusLine -> extra: line_number: String (required, unique), route_description: String (optional)

// ----------------------------------------------------------------------------
// 1.7 :FinancingProgram
// Real estate credit / financing program entity.
// Properties:
//   - name: String (required, unique) — e.g. "Minha Casa Minha Vida", "SBPE"
//   - max_property_value: Integer (required) — maximum property value in BRL
//   - max_income: Integer (optional) — maximum family income in BRL
//   - min_down_payment_pct: Float (optional) — minimum down payment %
//   - notes: String (optional) — additional program rules notes

// ----------------------------------------------------------------------------
// 1.8 :Bank
// Banking institution entity offering financing.
// Properties:
//   - name: String (required, unique) — e.g. "Caixa Econômica Federal"

// ----------------------------------------------------------------------------
// 1.9 :Amenity
// Controlled vocabulary node for property and condominium features.
// Properties:
//   - name: String (required, unique) — e.g. "pool", "gym", "bbq_area"
//   - category: String (required) — "leisure" | "security" | "convenience" | "view"

// ----------------------------------------------------------------------------
// 1.10 :UserProfile
// Client profile node inside the graph for recommendations.
// Properties:
//   - id: String (required, unique) — e.g. "profile-001"
//   - name: String (required) — client name
//   - budget_max: Integer (required) — maximum budget in BRL
//   - transaction_goal: String (required) — "buy" | "rent" | "invest"
//   - marital_status: String (optional)
//   - has_children: Boolean (required)
//   - children_ages: List<Integer> (optional)
//   - has_car: Boolean (optional)
//   - has_pet: Boolean (required)
//   - works_remote: Boolean (optional)
//   - prefers_beach: Boolean (optional)
//   - preferred_type: String (optional)

// ----------------------------------------------------------------------------
// 1.11 Future ML Seam (Declared-only in v1)
// Entities reserved for future ML integration (price regression & explainability).
// Labels:
//   - :MLModel (name: String)
//   - :FeatureName (name: String)
//   - :Explanation (id: String)


// ============================================================================
// 2. RELATIONSHIP TYPES (NORMATIVE REFERENCE)
// ============================================================================
//
// 2.1 Location & Structure:
//   (:Property)-[:LOCATED_IN]->(:Neighborhood)
//   (:Condominium)-[:LOCATED_IN]->(:Neighborhood)
//   (:Neighborhood)-[:BELONGS_TO]->(:City)
//   (:Property)-[:PART_OF]->(:Condominium)
//   (:Property)-[:BUILT_BY {year: Integer}]->(:Builder)
//
// 2.2 Characteristics & Amenities:
//   (:Property)-[:HAS_AMENITY]->(:Amenity)
//   (:Condominium)-[:HAS_AMENITY]->(:Amenity)
//   Note: Amenity inheritance happens via 2-hop traversal (:Property)-[:PART_OF]->(:Condominium)-[:HAS_AMENITY]->(:Amenity).
//
// 2.3 Proximity:
//   (:Property)-[:NEAR {distance_m: Integer (required), walk_minutes: Integer}]->(:School|:Hospital|:ShoppingMall|:Park|:Beach|:University)
//   (:Neighborhood)-[:NEAR {distance_m: Integer (required)}]->(:Beach|:University)
//   (:Neighborhood)-[:SERVED_BY]->(:BusLine)
//
// 2.4 Financing:
//   (:Property)-[:ACCEPTS]->(:FinancingProgram)
//   (:FinancingProgram)-[:OFFERED_BY]->(:Bank)
//
// 2.5 Client & Recommendation:
//   (:UserProfile)-[:PREFERS_NEIGHBORHOOD {weight: Float (required)}]->(:Neighborhood)
//   (:UserProfile)-[:WORKS_IN]->(:Neighborhood)
//   (:UserProfile)-[:INTERESTED_IN {created_at: String}]->(:Property)
//
// 2.6 ML Seam (Declared-only):
//   (:MLModel)-[:USES_FEATURE]->(:FeatureName)
//   (:Property)-[:EXPLAINED_BY]->(:Explanation)

// No-op query statement to ensure valid Cypher file execution
RETURN "schema.cypher referenced successfully" AS schema_status;
