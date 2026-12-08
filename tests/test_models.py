"""Behavioral tests for bakery domain models."""

from collections.abc import Callable
from dataclasses import FrozenInstanceError
from functools import partial
import math

import pytest

from kzp_lab.analysis import make_summary
from kzp_lab.models import BakeryItem, BakerySummary, Bread, Pastry


def test_bakery_item_properties_accept_valid_and_boundary_values() -> None:
    """Verify valid text, zero values, and property updates are retained."""
    item = BakeryItem("Хліб", "bread", 0, 0, 0, 0)

    item.name = "  Батон  "
    item.kind = "  pastry "
    item.weight = 450
    item.cost = 8.5
    item.price = 13.5
    item.minutes = 30

    assert item.name == "Батон"
    assert item.kind == "pastry"
    assert item.weight == 450.0
    assert item.cost == 8.5
    assert item.price == 13.5
    assert item.minutes == 30
    assert item.margin == 5.0


@pytest.mark.parametrize(
    ("attribute", "value"),
    [
        ("name", ""),
        ("name", "  "),
        ("kind", ""),
        ("weight", -1),
        ("weight", math.nan),
        ("cost", math.inf),
        ("price", "invalid"),
        ("minutes", -1),
        ("minutes", 1.5),
        ("minutes", True),
    ],
)
def test_bakery_item_setters_reject_invalid_values(
    attribute: str,
    value: object,
) -> None:
    """Verify invalid text and numeric property assignments raise ValueError."""
    item = BakeryItem("Хліб", "bread", 450, 8, 13, 30)

    with pytest.raises(ValueError):
        setattr(item, attribute, value)


def test_bakery_summary_is_frozen_and_implements_special_methods() -> None:
    """Verify summary equality, ordering, representations, and immutability."""
    smaller = BakerySummary(count=1, total_margin=5.5)
    equal = BakerySummary(count=1, total_margin=5.5)
    larger = BakerySummary(count=2, total_margin=7.0)

    assert smaller == equal
    assert smaller != larger
    assert str(smaller) == "BakerySummary(count=1, total_margin=5.5)"
    assert repr(smaller).startswith("BakerySummary(")
    assert smaller < larger
    with pytest.raises(FrozenInstanceError):
        smaller.count = 2


def test_bread_and_pastry_validate_fields_and_share_polymorphic_analysis() -> None:
    """Verify subtype fields and common analysis work through the shared interface."""
    bread = Bread(
        name="Батон",
        weight=450,
        cost=4,
        price=12,
        minutes=40,
        flour_type="пшеничне",
        crust_type="хрустка",
    )
    pastry = Pastry(
        name="Круасан",
        weight=90,
        cost=3,
        price=10,
        minutes=30,
        filling="шоколад",
    )

    summary = make_summary([bread, pastry])

    assert bread.flour_type == "пшеничне"
    assert bread.crust_type == "хрустка"
    assert pastry.filling == "шоколад"
    assert bread.calculate_margin(packaging_cost=1) == 7.0
    assert pastry.calculate_margin(filling_cost=1) == 6.0
    assert summary["count"] == 2
    assert summary["total_margin"] == 15.0
    assert summary["unique_kinds"] == {"bread", "pastry"}


@pytest.mark.parametrize(
    ("factory", "field"),
    [
        (partial(Bread, "Хліб", flour_type=" "), "flour_type"),
        (partial(Bread, "Хліб", crust_type=" "), "crust_type"),
        (partial(Pastry, "Тістечко", filling=" "), "filling"),
    ],
)
def test_subtypes_reject_empty_specific_fields(
    factory: Callable[[], BakeryItem],
    field: str,
) -> None:
    """Verify subtype-specific text fields are validated on construction."""
    with pytest.raises(ValueError, match=field):
        factory()
