import argparse
import sys
from collections.abc import Sequence
from importlib.metadata import version
from pathlib import Path

from .errors import DataError
from .loader import load_records
from .reporting import generate_report


def _build_parser() -> argparse.ArgumentParser:
    """Create the command-line parser for bakery report generation."""
    parser = argparse.ArgumentParser(
        prog="kzp-lab06",
        description="Обробити CSV-файл пекарні та зберегти текстовий звіт.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {version('kzp-labv25-chyvantukh-python')}",
    )
    parser.add_argument(
        "--input",
        "-i",
        type=Path,
        required=True,
        metavar="CSV",
        help="шлях до вхідного CSV-файлу",
    )
    parser.add_argument(
        "--output",
        "-o",
        type=Path,
        required=True,
        metavar="FILE",
        help="шлях до вихідного текстового звіту",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run bakery report generation and return an appropriate exit status."""
    args = _build_parser().parse_args(argv)
    try:
        records = load_records(args.input)
    except (DataError, UnicodeError) as error:
        print(f"Помилка вхідного CSV: {error}", file=sys.stderr)
        return 1
    try:
        generate_report(records, args.output)
    except (OSError, UnicodeError) as error:
        print(f"Не вдалося записати звіт: {error}", file=sys.stderr)
        return 1

    print(f"Звіт збережено: {args.output}")
    return 0
