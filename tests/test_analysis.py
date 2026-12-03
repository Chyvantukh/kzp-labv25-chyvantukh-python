import pytest

from kzp_lab06.analysis import (
    average_margin_by_kind,
    make_summary,
    margins,
    select_by_margin,
    unique_kinds,
)


def _records() -> list[dict[str, object]]:
    """Create bakery records covering the threshold boundary and two kinds."""
    return [
        {
            "name": "Хліб",
            "kind": "bread",
            "weight": 450.0,
            "cost": 10.0,
            "price": 15.0,
        },
        {
            "name": "Круасан",
            "kind": "pastry",
            "weight": 90.0,
            "cost": 8.0,
            "price": 13.5,
        },
        {
            "name": "Круасан XXL",
            "kind": "pastry",
            "weight": 180.0,
            "cost": 16.0,
            "price": 27.0,
        },
    ]


def test_margins_adds_price_minus_cost_without_mutating_input() -> None:
    """Verify margin values are calculated on copied records."""
    records = _records()

    calculated = margins(records)

    assert [record["margin"] for record in calculated] == [5.0, 5.5, 11.0]
    assert all("margin" not in record for record in records)


def test_select_by_margin_excludes_records_at_threshold() -> None:
    """Verify selection uses strict greater-than at the boundary."""
    selected = select_by_margin(_records())

    assert [record["name"] for record in selected] == ["Круасан", "Круасан XXL"]


def test_aggregates_use_only_selected_records() -> None:
    """Verify averages, kinds, and weight use only above-threshold records."""
    selected = select_by_margin(_records())

    assert average_margin_by_kind(selected) == {"pastry": 8.25}
    assert unique_kinds(selected) == {"pastry"}

    summary = make_summary(_records())

    assert summary["count"] == 2
    assert [record["name"] for record in summary["selected_records"]] == [
        "Круасан",
        "Круасан XXL",
    ]
    assert summary["average_margin_by_kind"] == {"pastry": 8.25}
    assert summary["unique_kinds"] == {"pastry"}
    assert summary["total_weight"] == 270.0
    assert summary["largest_margin"]["name"] == "Круасан XXL"


def test_make_summary_handles_empty_selection() -> None:
    """Verify no matching records produces empty aggregates and zero weight."""
    summary = make_summary(_records(), threshold=100.0)

    assert summary["count"] == 0
    assert summary["average_margin_by_kind"] == {}
    assert summary["unique_kinds"] == set()
    assert summary["largest_margin"] is None
    assert summary["total_weight"] == 0.0


@pytest.mark.parametrize(
    ("metrics", "labels", "expected"),
    [
        (("weight",), {"weight": "Загальна вага"}, {"Загальна вага": 270.0}),
        (
            ("weight", "cost"),
            {
                "weight": "Загальна вага",
                "cost": "Загальна собівартість",
            },
            {"Загальна вага": 270.0, "Загальна собівартість": 24.0},
        ),
    ],
)
def test_make_summary_accepts_metrics_args_and_label_kwargs(
    metrics: tuple[str, ...],
    labels: dict[str, str],
    expected: dict[str, float],
) -> None:
    """Verify one or more positional metrics and keyword labels are supported."""
    summary = make_summary(_records(), *metrics, threshold=5.0, **labels)

    assert {label: summary[label] for label in expected} == expected


def test_make_summary_rejects_unknown_metric() -> None:
    """Verify unsupported or text-only metric names raise ValueError."""
    with pytest.raises(ValueError, match="Невідома метрика"):
        make_summary(_records(), "name")


def test_make_summary_accepts_margin_metric_without_extra_label() -> None:
    """Verify the calculated margin field can be requested and summed."""
    summary = make_summary(_records(), "margin")

    assert summary["margin"] == 16.5
