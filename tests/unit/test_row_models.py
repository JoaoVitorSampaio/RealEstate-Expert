"""Unit tests for Pydantic CSV row validation models (app/models/entities.py)."""

import pytest
from pydantic import ValidationError

from app.models.entities import (
    AmenityRow,
    BuilderRow,
    CityRow,
    NeighborhoodRow,
    PropertyRow,
    RelNearRow,
    UserProfileRow,
)


def test_city_row_valid() -> None:
    row = CityRow(name="João Pessoa", state="PB")
    assert row.name == "João Pessoa"
    assert row.state == "PB"


def test_city_row_invalid_state() -> None:
    with pytest.raises(ValidationError):
        CityRow(name="João Pessoa", state="Paraíba")


def test_neighborhood_row_parsing_tags() -> None:
    row = NeighborhoodRow(
        name="Cabo Branco",
        city="João Pessoa",
        security_index=8.5,
        mobility_index=7.0,
        infrastructure_index=8.0,
        avg_price_m2_sale=10000,
        avg_price_m2_rent=45.0,
        appreciation_rate_yoy=8.5,
        population=15000,
        profile_tags="praiano; familiar ; nobre",  # string format
    )
    assert row.profile_tags == ["praiano", "familiar", "nobre"]


def test_builder_row_valid() -> None:
    row = BuilderRow(name="Alliance", segment="high_end", reputation_score=9.2)
    assert row.segment == "high_end"


def test_builder_row_invalid_segment() -> None:
    with pytest.raises(ValidationError):
        BuilderRow(name="Alliance", segment="luxury", reputation_score=9.2)


def test_property_row_valid() -> None:
    row = PropertyRow(
        id="prop-001",
        title="Apartamento vista mar",
        subtype="Apartment",
        transaction="sale",
        price_sale=500000,
        area_m2=75.0,
        bedrooms=2,
        bathrooms=2,
        parking_spots=1,
        pets_allowed=True,
        accepts_financing=True,
        neighborhood="Cabo Branco",
    )
    assert row.id == "prop-001"
    assert row.subtype == "Apartment"


def test_rel_near_distance_validation() -> None:
    row = RelNearRow(
        from_kind="property",
        from_key="prop-001",
        to_label="University",
        to_key="UFPB",
        distance_m=1200,
    )
    assert row.distance_m == 1200

    # Distance > 1500 must fail curation threshold constraint
    with pytest.raises(ValidationError):
        RelNearRow(
            from_kind="property",
            from_key="prop-001",
            to_label="University",
            to_key="UFPB",
            distance_m=1800,
        )


def test_user_profile_children_ages_parsing() -> None:
    row = UserProfileRow(
        id="user-001",
        name="Ana",
        budget_max=300000,
        transaction_goal="buy",
        has_children=True,
        children_ages="5; 10",
        has_pet=False,
    )
    assert row.children_ages == [5, 10]
