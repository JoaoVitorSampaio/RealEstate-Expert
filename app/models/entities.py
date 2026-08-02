"""Domain and CSV row validation models for Knowledge Graph entities (Doc 03, Doc 05)."""

from __future__ import annotations

from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator


# ============================================================================
# 1. NODE ROW MODELS (CSV DECODING & VALIDATION)
# ============================================================================

class CityRow(BaseModel):
    """Schema for cities.csv."""
    model_config = ConfigDict(frozen=True)

    name: str = Field(..., min_length=1)
    state: str = Field(..., min_length=2, max_length=2)


class NeighborhoodRow(BaseModel):
    """Schema for neighborhoods.csv."""
    model_config = ConfigDict(frozen=True)

    name: str = Field(..., min_length=1)
    city: str = Field(..., min_length=1)
    security_index: float = Field(..., ge=0.0, le=10.0)
    mobility_index: float = Field(..., ge=0.0, le=10.0)
    infrastructure_index: float = Field(..., ge=0.0, le=10.0)
    avg_price_m2_sale: int = Field(..., ge=0)
    avg_price_m2_rent: float | None = Field(default=None, ge=0.0)
    appreciation_rate_yoy: float
    population: int | None = Field(default=None, ge=0)
    profile_tags: list[str] = Field(default_factory=list)

    @field_validator("profile_tags", mode="before")
    @classmethod
    def parse_profile_tags(cls, v: Any) -> list[str]:
        if isinstance(v, str):
            return [tag.strip() for tag in v.split(";") if tag.strip()]
        if isinstance(v, list):
            return v
        return []


class CondominiumRow(BaseModel):
    """Schema for condominiums.csv."""
    model_config = ConfigDict(frozen=True)

    name: str = Field(..., min_length=1)
    security_24h: bool
    gated: bool


class BuilderRow(BaseModel):
    """Schema for builders.csv."""
    model_config = ConfigDict(frozen=True)

    name: str = Field(..., min_length=1)
    segment: Literal["economic", "standard", "high_end"]
    reputation_score: float = Field(..., ge=0.0, le=10.0)


class AmenityRow(BaseModel):
    """Schema for amenities.csv."""
    model_config = ConfigDict(frozen=True)

    name: str = Field(..., min_length=1)
    category: Literal["leisure", "security", "convenience", "view"]


class PropertyRow(BaseModel):
    """Schema for properties.csv."""
    model_config = ConfigDict(frozen=True)

    id: str = Field(..., min_length=1)
    title: str = Field(..., min_length=1)
    subtype: Literal["Apartment", "House", "Land"]
    transaction: Literal["sale", "rent", "both"]
    price_sale: int | None = Field(default=None, ge=0)
    price_rent: int | None = Field(default=None, ge=0)
    area_m2: float = Field(..., gt=0.0)
    bedrooms: int = Field(..., ge=0)
    bathrooms: int = Field(..., ge=0)
    parking_spots: int = Field(..., ge=0)
    iptu_year: int | None = Field(default=None, ge=0)
    condo_fee: int | None = Field(default=None, ge=0)
    pets_allowed: bool
    accepts_financing: bool
    year_built: int | None = Field(default=None, ge=1800)
    floor: int | None = Field(default=None, ge=0)
    has_elevator: bool | None = None
    has_balcony: bool | None = None
    furnished: bool | None = None
    neighborhood: str = Field(..., min_length=1)
    condominium: str | None = None
    builder: str | None = None
    built_year: int | None = None


# POI Models
class SchoolPOIRow(BaseModel):
    """Schema for pois_schools.csv."""
    model_config = ConfigDict(frozen=True)

    name: str = Field(..., min_length=1)
    lat: float | None = None
    lon: float | None = None
    type: Literal["public", "private"]
    ideb_score: float | None = Field(default=None, ge=0.0, le=10.0)


class HospitalPOIRow(BaseModel):
    """Schema for pois_hospitals.csv."""
    model_config = ConfigDict(frozen=True)

    name: str = Field(..., min_length=1)
    lat: float | None = None
    lon: float | None = None
    emergency: bool
    public: bool


class ShoppingMallPOIRow(BaseModel):
    """Schema for pois_malls.csv."""
    model_config = ConfigDict(frozen=True)

    name: str = Field(..., min_length=1)
    lat: float | None = None
    lon: float | None = None


class ParkPOIRow(BaseModel):
    """Schema for pois_parks.csv."""
    model_config = ConfigDict(frozen=True)

    name: str = Field(..., min_length=1)
    lat: float | None = None
    lon: float | None = None


class BeachPOIRow(BaseModel):
    """Schema for pois_beaches.csv."""
    model_config = ConfigDict(frozen=True)

    name: str = Field(..., min_length=1)
    lat: float | None = None
    lon: float | None = None


class UniversityPOIRow(BaseModel):
    """Schema for pois_universities.csv."""
    model_config = ConfigDict(frozen=True)

    name: str = Field(..., min_length=1)
    lat: float | None = None
    lon: float | None = None
    acronym: str = Field(..., min_length=1)


class BusLinePOIRow(BaseModel):
    """Schema for pois_buslines.csv."""
    model_config = ConfigDict(frozen=True)

    name: str = Field(..., min_length=1)
    lat: float | None = None
    lon: float | None = None
    line_number: str = Field(..., min_length=1)
    route_description: str | None = None


class FinancingProgramRow(BaseModel):
    """Schema for financing_programs.csv."""
    model_config = ConfigDict(frozen=True)

    name: str = Field(..., min_length=1)
    max_property_value: int = Field(..., ge=0)
    max_income: int | None = Field(default=None, ge=0)
    min_down_payment_pct: float | None = Field(default=None, ge=0.0, le=100.0)
    notes: str | None = None


class BankRow(BaseModel):
    """Schema for banks.csv."""
    model_config = ConfigDict(frozen=True)

    name: str = Field(..., min_length=1)


class UserProfileRow(BaseModel):
    """Schema for profiles.csv."""
    model_config = ConfigDict(frozen=True)

    id: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    budget_max: int = Field(..., ge=0)
    transaction_goal: Literal["buy", "rent", "invest"]
    marital_status: str | None = None
    has_children: bool
    children_ages: list[int] = Field(default_factory=list)
    has_car: bool | None = None
    has_pet: bool
    works_remote: bool | None = None
    prefers_beach: bool | None = None
    preferred_type: str | None = None

    @field_validator("children_ages", mode="before")
    @classmethod
    def parse_children_ages(cls, v: Any) -> list[int]:
        if isinstance(v, str):
            return [int(age.strip()) for age in v.split(";") if age.strip().isdigit()]
        if isinstance(v, list):
            return [int(x) for x in v]
        return []


# ============================================================================
# 2. EDGE ROW MODELS
# ============================================================================

class RelNearRow(BaseModel):
    """Schema for rel_near.csv."""
    model_config = ConfigDict(frozen=True)

    from_kind: Literal["property", "neighborhood"]
    from_key: str = Field(..., min_length=1)
    to_label: Literal["School", "Hospital", "ShoppingMall", "Park", "Beach", "University"]
    to_key: str = Field(..., min_length=1)
    distance_m: int = Field(..., ge=0, le=1500)
    walk_minutes: int | None = Field(default=None, ge=0)


class RelAmenityRow(BaseModel):
    """Schema for rel_amenities.csv."""
    model_config = ConfigDict(frozen=True)

    owner_kind: Literal["property", "condominium"]
    owner_key: str = Field(..., min_length=1)
    amenity_name: str = Field(..., min_length=1)


class RelAcceptsRow(BaseModel):
    """Schema for rel_accepts.csv."""
    model_config = ConfigDict(frozen=True)

    property_id: str = Field(..., min_length=1)
    program_name: str = Field(..., min_length=1)


class RelOfferedByRow(BaseModel):
    """Schema for rel_offered_by.csv."""
    model_config = ConfigDict(frozen=True)

    program_name: str = Field(..., min_length=1)
    bank_name: str = Field(..., min_length=1)


class RelServedByRow(BaseModel):
    """Schema for rel_served_by.csv."""
    model_config = ConfigDict(frozen=True)

    neighborhood: str = Field(..., min_length=1)
    line_number: str = Field(..., min_length=1)


class RelProfileRow(BaseModel):
    """Schema for rel_profiles.csv."""
    model_config = ConfigDict(frozen=True)

    profile_id: str = Field(..., min_length=1)
    rel_type: Literal["PREFERS_NEIGHBORHOOD", "WORKS_IN", "INTERESTED_IN"]
    target_key: str = Field(..., min_length=1)
    weight: float | None = Field(default=None, ge=0.0, le=1.0)
    created_at: str | None = None
