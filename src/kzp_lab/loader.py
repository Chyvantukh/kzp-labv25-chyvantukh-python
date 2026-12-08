import csv
import math
from pathlib import Path

from .errors import DataError
from .models import Bread, Pastry

REQUIRED_FIELDS = {"name", "kind", "weight", "cost", "price", "minutes"}


def _parse_float(
    row: dict[str, str | None],
    field: str,
    row_number: int,
) -> float:
    """Parse a finite, non-negative float field from a CSV row."""
    try:
        value = float(row[field])
    except (KeyError, TypeError, ValueError) as error:
        raise DataError(f"Рядок {row_number}: поле {field} має бути числом") from error
    if not math.isfinite(value) or value < 0:
        raise DataError(f"Рядок {row_number}: поле {field} має бути невід'ємним числом")
    return value


def _parse_int(
    row: dict[str, str | None],
    field: str,
    row_number: int,
) -> int:
    """Parse a non-negative integer field."""
    try:
        value = int(row[field])
    except (KeyError, TypeError, ValueError) as error:
        raise DataError(
            f"Рядок {row_number}: поле {field} має бути цілим числом"
        ) from error
    if value < 0:
        raise DataError(f"Рядок {row_number}: поле {field} має бути невід'ємним")
    return value


def load_records(path: Path) -> list[Bread | Pastry]:
    """Read bakery rows and create validated bread or pastry objects."""
    try:
        with path.open("r", encoding="utf-8", newline="") as source:
            reader = csv.DictReader(source)
            if reader.fieldnames is None:
                raise DataError("Порожній CSV-файл")
            if (
                len(reader.fieldnames) != len(REQUIRED_FIELDS)
                or set(reader.fieldnames) != REQUIRED_FIELDS
            ):
                raise DataError("Некоректний заголовок CSV")

            records: list[Bread | Pastry] = []
            for row_number, row in enumerate(reader, start=2):
                if None in row:
                    raise DataError(
                        f"Рядок {row_number}: кількість полів не відповідає заголовку"
                    )
                name = (row.get("name") or "").strip()
                kind = (row.get("kind") or "").strip()
                if not name:
                    raise DataError(
                        f"Рядок {row_number}: поле name не може бути порожнім"
                    )
                if not kind:
                    raise DataError(
                        f"Рядок {row_number}: поле kind не може бути порожнім"
                    )

                weight = _parse_float(row, "weight", row_number)
                cost = _parse_float(row, "cost", row_number)
                price = _parse_float(row, "price", row_number)
                minutes = _parse_int(row, "minutes", row_number)
                if kind not in {"bread", "pastry"}:
                    raise DataError(f"Рядок {row_number}: невідомий тип виробу: {kind}")
                try:
                    if kind == "bread":
                        item = Bread(
                            name=name,
                            weight=weight,
                            cost=cost,
                            price=price,
                            minutes=minutes,
                        )
                    else:
                        item = Pastry(
                            name=name,
                            weight=weight,
                            cost=cost,
                            price=price,
                            minutes=minutes,
                        )
                except ValueError as error:
                    raise DataError(f"Рядок {row_number}: {error}") from error
                records.append(item)
            return records
    except DataError:
        raise
    except OSError as error:
        raise DataError(f"Не вдалося прочитати файл: {path}") from error
