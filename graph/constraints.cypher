// Memgraph Version: 2.15+ (memgraph/memgraph-mage:2.15+)
// RealEstate Expert — Knowledge Graph Uniqueness & Existence Constraints
// Source: docs/03-knowledge-graph.md section 4
// Idempotent execution on Memgraph containers.

// ============================================================================
// 1. UNIQUENESS CONSTRAINTS
// ============================================================================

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

// ============================================================================
// 2. EXISTENCE CONSTRAINTS / LOADER VALIDATION NOTE
// ============================================================================
// Note: Memgraph Enterprise / MAGE supports existence constraints in Cypher.
// Community / standard Memgraph enforces property existence via the ingestion
// pipeline (load.cypher / IngestionService validation queries).
// The statements below document required properties for validation:
// - Property: p.title, p.transaction, p.area_m2, p.bedrooms, p.bathrooms, p.pets_allowed, p.accepts_financing
// - Neighborhood: n.security_index, n.mobility_index, n.infrastructure_index, n.avg_price_m2_sale, n.appreciation_rate_yoy
// - City: c.state
// - Condominium: c.security_24h, c.gated
// - Builder: b.segment, b.reputation_score
// - School: s.type
// - Hospital: h.emergency, h.public
// - Amenity: a.category
// - UserProfile: up.name, up.budget_max, up.transaction_goal, up.has_children, up.has_pet
