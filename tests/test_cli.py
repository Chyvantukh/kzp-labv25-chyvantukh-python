import os
import subprocess
import sys
from pathlib import Path

from kzp_lab.cli import main


def _run_cli_process(
    input_path: Path,
    output_path: Path,
) -> subprocess.CompletedProcess[str]:
    """Run the package CLI with UTF-8 output captured for assertions."""
    environment = os.environ.copy()
    environment["PYTHONUTF8"] = "1"
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "kzp_lab",
            "--input",
            str(input_path),
            "--output",
            str(output_path),
        ],
        cwd=Path(__file__).resolve().parents[1],
        capture_output=True,
        check=False,
        encoding="utf-8",
        env=environment,
    )


def test_main_generates_report_from_input_and_output_paths(
    tmp_path: Path,
    capsys,
) -> None:
    """Verify valid CLI arguments generate a report and return success."""
    input_path = tmp_path / "input.csv"
    output_path = tmp_path / "reports" / "report.txt"
    input_path.write_text(
        "name,kind,weight,cost,price,minutes\n"
        "Хліб,bread,450,10,15.5,40\n"
        "Багет,bread,350,10,15,35\n",
        encoding="utf-8",
    )

    status = main(
        [
            "--input",
            str(input_path),
            "--output",
            str(output_path),
        ]
    )

    report = output_path.read_text(encoding="utf-8")
    captured = capsys.readouterr()
    assert status == 0
    assert "Хліб | bread" in report
    assert "Багет | bread" not in report
    assert "Звіт збережено" in captured.out
    assert captured.err == ""


def test_main_reports_invalid_input_and_returns_nonzero(
    tmp_path: Path,
    capsys,
) -> None:
    """Verify an invalid CSV produces a readable error and failure status."""
    input_path = tmp_path / "invalid.csv"
    input_path.write_text("wrong,header\n", encoding="utf-8")
    output_path = tmp_path / "report.txt"

    status = main(
        [
            "--input",
            str(input_path),
            "--output",
            str(output_path),
        ]
    )

    captured = capsys.readouterr()
    assert status == 1
    assert "Помилка вхідного CSV" in captured.err
    assert "Некоректний заголовок CSV" in captured.err
    assert not output_path.exists()


def test_main_reports_unknown_kind_with_row_number(
    tmp_path: Path,
    capsys,
) -> None:
    """Verify unknown model types fail through the CLI with row context."""
    input_path = tmp_path / "unknown-kind.csv"
    input_path.write_text(
        "name,kind,weight,cost,price,minutes\nХліб,cake,450,10,15,30\n",
        encoding="utf-8",
    )
    output_path = tmp_path / "report.txt"

    status = main(
        [
            "--input",
            str(input_path),
            "--output",
            str(output_path),
        ]
    )

    captured = capsys.readouterr()
    assert status == 1
    assert "Рядок 2: невідомий тип виробу: cake" in captured.err
    assert not output_path.exists()


def test_main_reports_invalid_utf8_input_and_returns_nonzero(
    tmp_path: Path,
    capsys,
) -> None:
    """Verify invalid CSV encoding returns a readable input error."""
    input_path = tmp_path / "invalid-encoding.csv"
    input_path.write_bytes(
        b"name,kind,weight,cost,price,minutes\n\xff,bread,450,10,15,40\n"
    )

    status = main(
        [
            "--input",
            str(input_path),
            "--output",
            str(tmp_path / "report.txt"),
        ]
    )

    captured = capsys.readouterr()
    assert status == 1
    assert "Помилка вхідного CSV" in captured.err


def test_main_reports_output_write_error_and_returns_nonzero(
    tmp_path: Path,
    capsys,
) -> None:
    """Verify an unwritable output path produces a readable error."""
    input_path = tmp_path / "input.csv"
    input_path.write_text(
        "name,kind,weight,cost,price,minutes\nХліб,bread,450,10,15.5,40\n",
        encoding="utf-8",
    )
    blocked_parent = tmp_path / "not-a-directory"
    blocked_parent.write_text("file", encoding="utf-8")

    status = main(
        [
            "--input",
            str(input_path),
            "--output",
            str(blocked_parent / "report.txt"),
        ]
    )

    captured = capsys.readouterr()
    assert status == 1
    assert "Не вдалося записати звіт" in captured.err


def test_module_entrypoint_runs_from_command_line(tmp_path: Path) -> None:
    """Verify python -m starts the CLI and writes the requested report."""
    input_path = tmp_path / "input.csv"
    output_path = tmp_path / "report.txt"
    input_path.write_text(
        "name,kind,weight,cost,price,minutes\nХліб,bread,450,10,15.5,40\n",
        encoding="utf-8",
    )
    result = _run_cli_process(input_path, output_path)

    assert result.returncode == 0
    assert "Звіт збережено" in result.stdout
    assert "Хліб | bread" in output_path.read_text(encoding="utf-8")


def test_module_entrypoint_accepts_header_only_csv(tmp_path: Path) -> None:
    """Verify an empty CSV succeeds and generates an empty-result report."""
    input_path = tmp_path / "empty.csv"
    output_path = tmp_path / "report.txt"
    input_path.write_text(
        "name,kind,weight,cost,price,minutes\n",
        encoding="utf-8",
    )

    result = _run_cli_process(input_path, output_path)

    report = output_path.read_text(encoding="utf-8")
    assert result.returncode == 0
    assert "Звіт збережено" in result.stdout
    assert "Кількість відібраних записів: 0" in report
    assert "Відібрані записи:\n  немає\n" in report


def test_module_entrypoint_prints_version_without_processing_csv() -> None:
    """Verify --version prints package metadata and exits successfully."""
    result = subprocess.run(
        [sys.executable, "-m", "kzp_lab", "--version"],
        cwd=Path(__file__).resolve().parents[1],
        capture_output=True,
        check=False,
        encoding="utf-8",
    )

    assert result.returncode == 0
    assert result.stdout.strip() == "kzp-lab 2.0.0"
    assert result.stderr == ""


def test_module_entrypoint_returns_nonzero_for_invalid_csv(
    tmp_path: Path,
) -> None:
    """Verify invalid CLI input exits nonzero and explains the failure."""
    input_path = tmp_path / "invalid.csv"
    output_path = tmp_path / "report.txt"
    input_path.write_text("wrong,header\n", encoding="utf-8")
    result = _run_cli_process(input_path, output_path)

    assert result.returncode == 1
    assert "Помилка вхідного CSV" in result.stderr
    assert "Некоректний заголовок CSV" in result.stderr
    assert not output_path.exists()
