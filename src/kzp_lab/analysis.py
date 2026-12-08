from collections.abc import Iterable, Mapping

from .models import BakerySummary, MarginCalculable

DEFAULT_MARGIN_THRESHOLD = 5.0
BakeryRecord = Mapping[str, object] | MarginCalculable


def _record_with_margin(record: BakeryRecord) -> dict[str, object]:
    """Convert a mapping or protocol-compatible item into an analyzed record."""
    if isinstance(record, Mapping):
        return {
            **record,
            "margin": float(record["price"]) - float(record["cost"]),
        }
    return {
        "name": record.name,
        "kind": record.kind,
        "weight": record.weight,
        "cost": record.cost,
        "price": record.price,
        "minutes": record.minutes,
        "margin": record.calculate_margin(),
    }


def margins(records: Iterable[BakeryRecord]) -> list[dict[str, object]]:
    """Return normalized records with margins from their shared interface."""
    return [_record_with_margin(record) for record in records]


def select_by_margin(
    records: Iterable[BakeryRecord],
    threshold: float = DEFAULT_MARGIN_THRESHOLD,
) -> list[dict[str, object]]:
    """Select records whose calculated margin is strictly above threshold."""
    return [
        record for record in margins(records) if float(record["margin"]) > threshold
    ]


def average_margin_by_kind(
    records: Iterable[BakeryRecord],
) -> dict[str, float]:
    """Calculate average margin per kind from the provided records."""
    totals: dict[str, float] = {}
    counts: dict[str, int] = {}
    for record in records:
        if isinstance(record, Mapping):
            kind = str(record["kind"])
            margin = float(record["margin"])
        else:
            kind = record.kind
            margin = record.calculate_margin()
        totals[kind] = totals.get(kind, 0.0) + margin
        counts[kind] = counts.get(kind, 0) + 1
    return {kind: totals[kind] / counts[kind] for kind in sorted(totals)}


def unique_kinds(records: Iterable[BakeryRecord]) -> set[str]:
    """Return the unique kind values from the provided records."""
    return {
        str(record["kind"]) if isinstance(record, Mapping) else record.kind
        for record in records
    }


def make_summary(
    records: Iterable[BakeryRecord],
    *metrics: str,
    threshold: float = DEFAULT_MARGIN_THRESHOLD,
    **labels: str,
) -> BakerySummary:
    """Summarize filtered records and optional numeric metric totals."""
    known_metrics = {"weight", "cost", "price", "minutes", "margin"}
    selected = select_by_margin(list(records), threshold)
    largest_margin = (
        max(selected, key=lambda record: float(record["margin"])) if selected else None
    )
    extra: dict[str, float] = {}
    for metric in metrics:
        if metric not in known_metrics:
            raise ValueError(f"Невідома метрика: {metric}")
        key = labels.get(metric, metric)
        extra[key] = sum(float(record[metric]) for record in selected)
    margin = sum(float(record["margin"]) for record in selected)
    return BakerySummary(
        count=len(selected),
        total_margin=margin,
        selected_records=tuple(selected),
        average_margin_by_kind=average_margin_by_kind(selected),
        unique_kinds=frozenset(unique_kinds(selected)),
        largest_margin=largest_margin,
        total_weight=sum(float(record["weight"]) for record in selected),
        extra=extra,
    )
