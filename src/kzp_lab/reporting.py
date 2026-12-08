from collections.abc import Iterable
from pathlib import Path

from .analysis import BakeryRecord, DEFAULT_MARGIN_THRESHOLD, make_summary
from .models import BakerySummary


def format_report(summary: BakerySummary, threshold: float) -> str:
    """Format summary indicators as deterministic UTF-8-ready text."""
    lines = [
        "ЗВІТ ПРО ОБРОБКУ ДАНИХ ПЕКАРНІ",
        f"Порогова маржа: {threshold:.2f}",
        f"Кількість відібраних записів: {summary['count']}",
        "",
        "Відібрані записи:",
    ]
    selected_records = sorted(
        summary["selected_records"],
        key=lambda record: (
            str(record["kind"]),
            str(record["name"]),
            float(record["weight"]),
            float(record["cost"]),
            float(record["price"]),
            int(record["minutes"]),
        ),
    )
    if selected_records:
        lines.append("  Назва | Вид | Вага | Собівартість | Ціна | Час (хв) | Маржа")
        lines.extend(
            "  "
            f"{record['name']} | {record['kind']} | "
            f"{float(record['weight']):.2f} | {float(record['cost']):.2f} | "
            f"{float(record['price']):.2f} | {record['minutes']} | "
            f"{float(record['margin']):.2f}"
            for record in selected_records
        )
    else:
        lines.append("  немає")
    lines.extend(["", "Середня маржа за видом виробу:"])
    averages = summary["average_margin_by_kind"]
    if averages:
        lines.extend(
            f"  {kind}: {float(average):.2f}"
            for kind, average in sorted(averages.items())
        )
    else:
        lines.append("  немає")

    kinds = sorted(summary["unique_kinds"])
    lines.append("Унікальні види виробів: " + (", ".join(kinds) if kinds else "немає"))
    largest = summary["largest_margin"]
    if largest is None:
        lines.append("Найбільша маржа: немає")
    else:
        lines.append(f"Найбільша маржа: {float(largest['margin']):.2f}")
    lines.append(f"Загальна вага: {float(summary['total_weight']):.2f}")
    return "\n".join(lines) + "\n"


def write_report(path: Path, text: str) -> None:
    """Create parent directories and save report text as UTF-8."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as output:
        output.write(text)


def generate_report(
    records: Iterable[BakeryRecord],
    output_path: Path,
    threshold: float = DEFAULT_MARGIN_THRESHOLD,
) -> None:
    """Summarize records, format the report, and save it to the given path."""
    summary = make_summary(records, threshold=threshold)
    write_report(output_path, format_report(summary, threshold))
