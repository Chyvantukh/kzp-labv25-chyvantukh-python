from pathlib import Path

import pytest

from kzp_lab.errors import DataError
from kzp_lab.loader import load_records
from kzp_lab.models import Bread

HEADER = "name,kind,weight,cost,price,minutes\n"


def test_load_records_converts_fields_and_normalizes_text(
    tmp_path: Path,
) -> None:
    """Verify a valid quoted CSV row is converted to typed values."""
    path = tmp_path / "input.csv"
    path.write_text(
        HEADER + '"Батон, французький",bread,450,18.50,24.00,40\n',
        encoding="utf-8",
    )

    records = load_records(path)

    assert len(records) == 1
    record = records[0]
    assert isinstance(record, Bread)
    assert record.name == "Батон, французький"
    assert record.kind == "bread"
    assert record.weight == 450.0
    assert record.cost == 18.5
    assert record.price == 24.0
    assert record.minutes == 40


def test_load_records_accepts_empty_but_headered_csv(
    tmp_path: Path,
) -> None:
    """Verify a CSV containing only a valid header returns an empty list."""
    path = tmp_path / "empty.csv"
    path.write_text(HEADER, encoding="utf-8")

    assert load_records(path) == []


def test_load_records_rejects_empty_file(tmp_path: Path) -> None:
    """Verify a completely empty file raises a clear DataError."""
    path = tmp_path / "empty.csv"
    path.write_text("", encoding="utf-8")

    with pytest.raises(DataError, match="Порожній CSV-файл"):
        load_records(path)


@pytest.mark.parametrize(
    ("row", "message"),
    [
        ("Хліб,bread,not-a-number,10,15,30", "Рядок 2: поле weight"),
        ("Хліб,bread,450,-1,15,30", "Рядок 2: поле cost"),
        ("Хліб,bread,450,10,,30", "Рядок 2: поле price"),
        ("Хліб,bread,450,10,not-a-price,30", "Рядок 2: поле price"),
        (
            "Хліб,bread,450,10,NaN,30",
            "Рядок 2: поле price має бути невід'ємним числом",
        ),
        (
            "Хліб,bread,450,10,Infinity,30",
            "Рядок 2: поле price має бути невід'ємним числом",
        ),
        ("Хліб,bread,450,10,15,30.5", "Рядок 2: поле minutes"),
        ("Хліб,bread,450,10,15,-1", "Рядок 2: поле minutes"),
        ("Хліб,bread,450,10,15", "Рядок 2: поле minutes"),
        (",bread,450,10,15,30", "Рядок 2: поле name"),
        ("Хліб,,450,10,15,30", "Рядок 2: поле kind"),
    ],
)
def test_load_records_reports_invalid_row(
    tmp_path: Path,
    row: str,
    message: str,
) -> None:
    """Verify invalid fields include the CSV row number."""
    path = tmp_path / "invalid.csv"
    path.write_text(HEADER + row + "\n", encoding="utf-8")

    with pytest.raises(DataError, match=message):
        load_records(path)


def test_load_records_rejects_missing_column(tmp_path: Path) -> None:
    """Verify required CSV headers are enforced."""
    path = tmp_path / "missing-column.csv"
    path.write_text(
        "name,kind,weight,cost,price\nХліб,bread,450,10,15\n",
        encoding="utf-8",
    )

    with pytest.raises(DataError, match="Некоректний заголовок CSV"):
        load_records(path)


def test_load_records_rejects_duplicate_column_name(tmp_path: Path) -> None:
    """Verify duplicate CSV headers are rejected rather than overwritten."""
    path = tmp_path / "duplicate-column.csv"
    path.write_text(
        "name,kind,weight,cost,price,minutes,name\n",
        encoding="utf-8",
    )

    with pytest.raises(DataError, match="Некоректний заголовок CSV"):
        load_records(path)


def test_load_records_rejects_extra_row_values(tmp_path: Path) -> None:
    """Verify row values beyond the header columns are rejected."""
    path = tmp_path / "extra-value.csv"
    path.write_text(
        HEADER + "Хліб,bread,450,10,15,30,unexpected\n",
        encoding="utf-8",
    )

    with pytest.raises(
        DataError,
        match="Рядок 2: кількість полів не відповідає заголовку",
    ):
        load_records(path)


def test_load_records_preserves_file_read_error(tmp_path: Path) -> None:
    """Verify missing files are wrapped as DataError with file context."""
    path = tmp_path / "missing.csv"

    with pytest.raises(DataError, match="Не вдалося прочитати файл"):
        load_records(path)
