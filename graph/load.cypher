// Memgraph Version: 2.15+ (memgraph/memgraph-mage:2.15+)
// RealEstate Expert — Idempotent Data Ingestion Script
// Source: docs/03-knowledge-graph.md section 6 & docs/05-data-ingestion.md
// Input directory inside container: /data/csv/ (or file:///data/csv/)
// Runnable via `make seed` or `mgconsole < graph/load.cypher`

// ============================================================================
// 1. CITIES & NEIGHBORHOODS
// ============================================================================

LOAD CSV FROM "/data/csv/cities.csv" WITH HEADER AS row
MERGE (c:City {name: row.name})
SET c.state = row.state;

LOAD CSV FROM "/data/csv/neighborhoods.csv" WITH HEADER AS row
MERGE (n:Neighborhood {name: row.name})
SET n.security_index = toFloat(row.security_index),
    n.mobility_index = toFloat(row.mobility_index),
    n.infrastructure_index = toFloat(row.infrastructure_index),
    n.avg_price_m2_sale = toInteger(row.avg_price_m2_sale),
    n.avg_price_m2_rent = CASE WHEN row.avg_price_m2_rent IS NOT NULL AND row.avg_price_m2_rent <> "" THEN toFloat(row.avg_price_m2_rent) ELSE null END,
    n.appreciation_rate_yoy = toFloat(row.appreciation_rate_yoy),
    n.population = CASE WHEN row.population IS NOT NULL AND row.population <> "" THEN toInteger(row.population) ELSE null END,
    n.profile_tags = split(row.profile_tags, ";")
WITH n, row
MATCH (c:City {name: row.city})
MERGE (n)-[:BELONGS_TO]->(c);

// ============================================================================
// 2. CONDOMINIUMS & BUILDERS & AMENITIES
// ============================================================================

LOAD CSV FROM "/data/csv/condominiums.csv" WITH HEADER AS row
MERGE (co:Condominium {name: row.name})
SET co.security_24h = toBoolean(row.security_24h),
    co.gated = toBoolean(row.gated);

LOAD CSV FROM "/data/csv/builders.csv" WITH HEADER AS row
MERGE (b:Builder {name: row.name})
SET b.segment = row.segment,
    b.reputation_score = toFloat(row.reputation_score);

LOAD CSV FROM "/data/csv/amenities.csv" WITH HEADER AS row
MERGE (a:Amenity {name: row.name})
SET a.category = row.category;

// ============================================================================
// 3. POINTS OF INTEREST (POIs)
// ============================================================================

LOAD CSV FROM "/data/csv/pois_schools.csv" WITH HEADER AS row
MERGE (s:School {name: row.name})
SET s.lat = CASE WHEN row.lat <> "" THEN toFloat(row.lat) ELSE null END,
    s.lon = CASE WHEN row.lon <> "" THEN toFloat(row.lon) ELSE null END,
    s.type = row.type,
    s.ideb_score = CASE WHEN row.ideb_score <> "" THEN toFloat(row.ideb_score) ELSE null END;

LOAD CSV FROM "/data/csv/pois_hospitals.csv" WITH HEADER AS row
MERGE (h:Hospital {name: row.name})
SET h.lat = CASE WHEN row.lat <> "" THEN toFloat(row.lat) ELSE null END,
    h.lon = CASE WHEN row.lon <> "" THEN toFloat(row.lon) ELSE null END,
    h.emergency = toBoolean(row.emergency),
    h.public = toBoolean(row.public);

LOAD CSV FROM "/data/csv/pois_malls.csv" WITH HEADER AS row
MERGE (m:ShoppingMall {name: row.name})
SET m.lat = CASE WHEN row.lat <> "" THEN toFloat(row.lat) ELSE null END,
    m.lon = CASE WHEN row.lon <> "" THEN toFloat(row.lon) ELSE null END;

LOAD CSV FROM "/data/csv/pois_parks.csv" WITH HEADER AS row
MERGE (pk:Park {name: row.name})
SET pk.lat = CASE WHEN row.lat <> "" THEN toFloat(row.lat) ELSE null END,
    pk.lon = CASE WHEN row.lon <> "" THEN toFloat(row.lon) ELSE null END;

LOAD CSV FROM "/data/csv/pois_beaches.csv" WITH HEADER AS row
MERGE (be:Beach {name: row.name})
SET be.lat = CASE WHEN row.lat <> "" THEN toFloat(row.lat) ELSE null END,
    be.lon = CASE WHEN row.lon <> "" THEN toFloat(row.lon) ELSE null END;

LOAD CSV FROM "/data/csv/pois_universities.csv" WITH HEADER AS row
MERGE (u:University {acronym: row.acronym})
SET u.name = row.name,
    u.lat = CASE WHEN row.lat <> "" THEN toFloat(row.lat) ELSE null END,
    u.lon = CASE WHEN row.lon <> "" THEN toFloat(row.lon) ELSE null END;

LOAD CSV FROM "/data/csv/pois_buslines.csv" WITH HEADER AS row
MERGE (bl:BusLine {line_number: row.line_number})
SET bl.name = row.name,
    bl.route_description = row.route_description;

// ============================================================================
// 4. FINANCING PROGRAMS, BANKS & PROFILES
// ============================================================================

LOAD CSV FROM "/data/csv/financing_programs.csv" WITH HEADER AS row
MERGE (f:FinancingProgram {name: row.name})
SET f.max_property_value = toInteger(row.max_property_value),
    f.max_income = CASE WHEN row.max_income <> "" THEN toInteger(row.max_income) ELSE null END,
    f.min_down_payment_pct = CASE WHEN row.min_down_payment_pct <> "" THEN toFloat(row.min_down_payment_pct) ELSE null END,
    f.notes = row.notes;

LOAD CSV FROM "/data/csv/banks.csv" WITH HEADER AS row
MERGE (bk:Bank {name: row.name});

LOAD CSV FROM "/data/csv/profiles.csv" WITH HEADER AS row
MERGE (up:UserProfile {id: row.id})
SET up.name = row.name,
    up.budget_max = toInteger(row.budget_max),
    up.transaction_goal = row.transaction_goal,
    up.marital_status = CASE WHEN row.marital_status <> "" THEN row.marital_status ELSE null END,
    up.has_children = toBoolean(row.has_children),
    up.children_ages = CASE WHEN row.children_ages <> "" THEN split(row.children_ages, ";") ELSE null END,
    up.has_car = CASE WHEN row.has_car <> "" THEN toBoolean(row.has_car) ELSE null END,
    up.has_pet = toBoolean(row.has_pet),
    up.works_remote = CASE WHEN row.works_remote <> "" THEN toBoolean(row.works_remote) ELSE null END,
    up.prefers_beach = CASE WHEN row.prefers_beach <> "" THEN toBoolean(row.prefers_beach) ELSE null END,
    up.preferred_type = CASE WHEN row.preferred_type <> "" THEN row.preferred_type ELSE null END;

// ============================================================================
// 5. PROPERTIES (WITH SUBTYPES & LOCATION/STRUCTURE EDGES)
// ============================================================================

LOAD CSV FROM "/data/csv/properties.csv" WITH HEADER AS row
MERGE (p:Property {id: row.id})
SET p.title = row.title,
    p.transaction = row.transaction,
    p.price_sale = CASE WHEN row.price_sale <> "" THEN toInteger(row.price_sale) ELSE null END,
    p.price_rent = CASE WHEN row.price_rent <> "" THEN toInteger(row.price_rent) ELSE null END,
    p.area_m2 = toFloat(row.area_m2),
    p.bedrooms = toInteger(row.bedrooms),
    p.bathrooms = toInteger(row.bathrooms),
    p.parking_spots = toInteger(row.parking_spots),
    p.iptu_year = CASE WHEN row.iptu_year <> "" THEN toInteger(row.iptu_year) ELSE null END,
    p.condo_fee = CASE WHEN row.condo_fee <> "" THEN toInteger(row.condo_fee) ELSE null END,
    p.pets_allowed = toBoolean(row.pets_allowed),
    p.accepts_financing = toBoolean(row.accepts_financing),
    p.year_built = CASE WHEN row.year_built <> "" THEN toInteger(row.year_built) ELSE null END,
    p.floor = CASE WHEN row.floor <> "" THEN toInteger(row.floor) ELSE null END,
    p.has_elevator = CASE WHEN row.has_elevator <> "" THEN toBoolean(row.has_elevator) ELSE null END,
    p.has_balcony = CASE WHEN row.has_balcony <> "" THEN toBoolean(row.has_balcony) ELSE null END,
    p.furnished = CASE WHEN row.furnished <> "" THEN toBoolean(row.furnished) ELSE null END;

// Apply subtype secondary labels
LOAD CSV FROM "/data/csv/properties.csv" WITH HEADER AS row
MATCH (p:Property {id: row.id})
WHERE row.subtype = "Apartment"
SET p:Apartment;

LOAD CSV FROM "/data/csv/properties.csv" WITH HEADER AS row
MATCH (p:Property {id: row.id})
WHERE row.subtype = "House"
SET p:House;

LOAD CSV FROM "/data/csv/properties.csv" WITH HEADER AS row
MATCH (p:Property {id: row.id})
WHERE row.subtype = "Land"
SET p:Land;

// Connect Property -> Neighborhood
LOAD CSV FROM "/data/csv/properties.csv" WITH HEADER AS row
MATCH (p:Property {id: row.id})
MATCH (n:Neighborhood {name: row.neighborhood})
MERGE (p)-[:LOCATED_IN]->(n);

// Connect Property -> Condominium (optional)
LOAD CSV FROM "/data/csv/properties.csv" WITH HEADER AS row
WITH row WHERE row.condominium IS NOT NULL AND row.condominium <> ""
MATCH (p:Property {id: row.id})
MATCH (co:Condominium {name: row.condominium})
MERGE (p)-[:PART_OF]->(co);

// Connect Property -> Builder (optional)
LOAD CSV FROM "/data/csv/properties.csv" WITH HEADER AS row
WITH row WHERE row.builder IS NOT NULL AND row.builder <> ""
MATCH (p:Property {id: row.id})
MATCH (b:Builder {name: row.builder})
MERGE (p)-[r:BUILT_BY]->(b)
SET r.year = CASE WHEN row.built_year <> "" THEN toInteger(row.built_year) ELSE null END;

// ============================================================================
// 6. RELATIONSHIP EDGE FILES
// ============================================================================

// 6.1 Proximity Edges (rel_near.csv)
LOAD CSV FROM "/data/csv/rel_near.csv" WITH HEADER AS row
WITH row WHERE row.from_kind = "property" AND row.to_label = "School"
MATCH (p:Property {id: row.from_key})
MATCH (target:School {name: row.to_key})
MERGE (p)-[r:NEAR]->(target)
SET r.distance_m = toInteger(row.distance_m),
    r.walk_minutes = CASE WHEN row.walk_minutes <> "" THEN toInteger(row.walk_minutes) ELSE null END;

LOAD CSV FROM "/data/csv/rel_near.csv" WITH HEADER AS row
WITH row WHERE row.from_kind = "property" AND row.to_label = "Hospital"
MATCH (p:Property {id: row.from_key})
MATCH (target:Hospital {name: row.to_key})
MERGE (p)-[r:NEAR]->(target)
SET r.distance_m = toInteger(row.distance_m),
    r.walk_minutes = CASE WHEN row.walk_minutes <> "" THEN toInteger(row.walk_minutes) ELSE null END;

LOAD CSV FROM "/data/csv/rel_near.csv" WITH HEADER AS row
WITH row WHERE row.from_kind = "property" AND row.to_label = "ShoppingMall"
MATCH (p:Property {id: row.from_key})
MATCH (target:ShoppingMall {name: row.to_key})
MERGE (p)-[r:NEAR]->(target)
SET r.distance_m = toInteger(row.distance_m),
    r.walk_minutes = CASE WHEN row.walk_minutes <> "" THEN toInteger(row.walk_minutes) ELSE null END;

LOAD CSV FROM "/data/csv/rel_near.csv" WITH HEADER AS row
WITH row WHERE row.from_kind = "property" AND row.to_label = "Park"
MATCH (p:Property {id: row.from_key})
MATCH (target:Park {name: row.to_key})
MERGE (p)-[r:NEAR]->(target)
SET r.distance_m = toInteger(row.distance_m),
    r.walk_minutes = CASE WHEN row.walk_minutes <> "" THEN toInteger(row.walk_minutes) ELSE null END;

LOAD CSV FROM "/data/csv/rel_near.csv" WITH HEADER AS row
WITH row WHERE row.from_kind = "property" AND row.to_label = "Beach"
MATCH (p:Property {id: row.from_key})
MATCH (target:Beach {name: row.to_key})
MERGE (p)-[r:NEAR]->(target)
SET r.distance_m = toInteger(row.distance_m),
    r.walk_minutes = CASE WHEN row.walk_minutes <> "" THEN toInteger(row.walk_minutes) ELSE null END;

LOAD CSV FROM "/data/csv/rel_near.csv" WITH HEADER AS row
WITH row WHERE row.from_kind = "property" AND row.to_label = "University"
MATCH (p:Property {id: row.from_key})
MATCH (target:University {acronym: row.to_key})
MERGE (p)-[r:NEAR]->(target)
SET r.distance_m = toInteger(row.distance_m),
    r.walk_minutes = CASE WHEN row.walk_minutes <> "" THEN toInteger(row.walk_minutes) ELSE null END;

LOAD CSV FROM "/data/csv/rel_near.csv" WITH HEADER AS row
WITH row WHERE row.from_kind = "neighborhood" AND row.to_label = "Beach"
MATCH (n:Neighborhood {name: row.from_key})
MATCH (target:Beach {name: row.to_key})
MERGE (n)-[r:NEAR]->(target)
SET r.distance_m = toInteger(row.distance_m);

LOAD CSV FROM "/data/csv/rel_near.csv" WITH HEADER AS row
WITH row WHERE row.from_kind = "neighborhood" AND row.to_label = "University"
MATCH (n:Neighborhood {name: row.from_key})
MATCH (target:University {acronym: row.to_key})
MERGE (n)-[r:NEAR]->(target)
SET r.distance_m = toInteger(row.distance_m);

// 6.2 Amenities Edges (rel_amenities.csv)
LOAD CSV FROM "/data/csv/rel_amenities.csv" WITH HEADER AS row
WITH row WHERE row.owner_kind = "property"
MATCH (p:Property {id: row.owner_key})
MATCH (a:Amenity {name: row.amenity_name})
MERGE (p)-[:HAS_AMENITY]->(a);

LOAD CSV FROM "/data/csv/rel_amenities.csv" WITH HEADER AS row
WITH row WHERE row.owner_kind = "condominium"
MATCH (co:Condominium {name: row.owner_key})
MATCH (a:Amenity {name: row.amenity_name})
MERGE (co)-[:HAS_AMENITY]->(a);

// 6.3 Accepts Financing (rel_accepts.csv)
LOAD CSV FROM "/data/csv/rel_accepts.csv" WITH HEADER AS row
MATCH (p:Property {id: row.property_id})
MATCH (f:FinancingProgram {name: row.program_name})
MERGE (p)-[:ACCEPTS]->(f);

// 6.4 Offered By Bank (rel_offered_by.csv)
LOAD CSV FROM "/data/csv/rel_offered_by.csv" WITH HEADER AS row
MATCH (f:FinancingProgram {name: row.program_name})
MATCH (bk:Bank {name: row.bank_name})
MERGE (f)-[:OFFERED_BY]->(bk);

// 6.5 Served By Bus (rel_served_by.csv)
LOAD CSV FROM "/data/csv/rel_served_by.csv" WITH HEADER AS row
MATCH (n:Neighborhood {name: row.neighborhood})
MATCH (bl:BusLine {line_number: row.line_number})
MERGE (n)-[:SERVED_BY]->(bl);

// 6.6 Profile Edges (rel_profiles.csv)
LOAD CSV FROM "/data/csv/rel_profiles.csv" WITH HEADER AS row
WITH row WHERE row.rel_type = "PREFERS_NEIGHBORHOOD"
MATCH (up:UserProfile {id: row.profile_id})
MATCH (n:Neighborhood {name: row.target_key})
MERGE (up)-[r:PREFERS_NEIGHBORHOOD]->(n)
SET r.weight = toFloat(row.weight);

LOAD CSV FROM "/data/csv/rel_profiles.csv" WITH HEADER AS row
WITH row WHERE row.rel_type = "WORKS_IN"
MATCH (up:UserProfile {id: row.profile_id})
MATCH (n:Neighborhood {name: row.target_key})
MERGE (up)-[:WORKS_IN]->(n);

LOAD CSV FROM "/data/csv/rel_profiles.csv" WITH HEADER AS row
WITH row WHERE row.rel_type = "INTERESTED_IN"
MATCH (up:UserProfile {id: row.profile_id})
MATCH (p:Property {id: row.target_key})
MERGE (up)-[r:INTERESTED_IN]->(p)
SET r.created_at = row.created_at;

// ============================================================================
// 7. INGESTION VERIFICATION SUMMARY QUERY
// ============================================================================

MATCH (n)
WITH labels(n) AS node_labels, count(n) AS count
RETURN "NODES" AS type, node_labels AS label, count
UNION ALL
MATCH ()-[r]->()
RETURN "RELATIONSHIPS" AS type, [type(r)] AS label, count(r) AS count;
