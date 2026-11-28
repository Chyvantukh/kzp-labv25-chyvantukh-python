from pathlib import Path

from kzp_lab06.analysis import make_summary
from kzp_lab06.reporting import format_report, generate_report


def _records() -> list[dict[str, object]]:
    """Create records used to verify deterministic bakery report output."""
    return [
        {
            "name": "Круасан",
            "kind": "pastry",
            "weight": 90.0,
            "cost": 8.0,
            "price": 13.5,
            "minutes": 30,
        },
        {
            "name": "Батон",
            "kind": "bread",
            "weight": 450.0,
            "cost": 18.5,
            "price": 24.0,
            "minutes": 40,
        },
    ]


def test_format_report_has_stable_order_and_values() -> None:
    """Verify categories are sorted and all report values are formatted."""
    summary = make_summary(_records())

    report = format_report(summary, threshold=5.0)

    assert report == (
        "ЗВІТ ПРО ОБРОБКУ ДАНИХ ПЕКАРНІ\n"
        "Порогова маржа: 5.00\n"
        "Кількість відібраних записів: 2\n"
        "\n"
        "Відібрані записи:\n"
        "  Назва | Вид | Вага | Собівартість | Ціна | Час (хв) | Маржа\n"
        "  Батон | bread | 450.00 | 18.50 | 24.00 | 40 | 5.50\n"
        "  Круасан | pastry | 90.00 | 8.00 | 13.50 | 30 | 5.50\n"
        "\n"
        "Середня маржа за видом виробу:\n"
        "  bread: 5.50\n"
        "  pastry: 5.50\n"
        "Унікальні види виробів: bread, pastry\n"
        "Найбільша маржа: 5.50\n"
        "Загальна вага: 540.00\n"
    )


def test_format_report_handles_empty_selection() -> None:
    """Verify an empty selection produces readable zero/empty indicators."""
    summary = make_summary(_records(), threshold=100.0)

    report = format_report(summary, threshold=100.0)

    assert "Кількість відібраних записів: 0\n" in report
    assert "Відібрані записи:\n  немає\n" in report
    assert "Середня маржа за видом виробу:\n  немає\n" in report
    assert "Унікальні види виробів: немає\n" in report
    assert "Найбільша маржа: немає\n" in report
    assert "Загальна вага: 0.00\n" in report


def test_generate_report_saves_utf8_file(tmp_path: Path) -> None:
    """Verify the report is written to the caller-selected output path."""
    output_path = tmp_path / "reports" / "bakery.txt"

    generate_report(_records(), output_path)

    saved_report = output_path.read_text(encoding="utf-8")
    assert saved_report.startswith("ЗВІТ ПРО ОБРОБКУ ДАНИХ ПЕКАРНІ\n")
    assert "Загальна вага: 540.00\n" in saved_report
