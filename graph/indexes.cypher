// Memgraph Version: 2.15+ (memgraph/memgraph-mage:2.15+)
// RealEstate Expert — Knowledge Graph Indexes
// Source: docs/03-knowledge-graph.md section 5
// Idempotent execution on Memgraph containers.

// ============================================================================
// INDEXES FOR QUERY OPTIMIZATION & TRAVERSAL PERFORMANCE
// ============================================================================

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
