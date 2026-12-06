"""Тести CLI-інтерфейсу kzp_lab07 на успішному та помилковому сценаріях."""

from pathlib import Path

import pytest

from kzp_lab07 import __version__
from kzp_lab07.cli import main


def test_lab07_cli_success_and_preserves_input(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Перевіряє успішний запуск CLI (код 0), створення звіту і незмінність вхідного CSV."""
    input_csv = tmp_path / "utility.csv"
    original_csv = (
        "meter,date,value,tariff\n"
        '"Електроенергія, день",2026-09-01,145.5,4.32\n'
        "Вода,2026-09-02,12.3,30.50\n"
        "Газ,2026-09-03,45.0,7.96\n"
    )
    input_csv.write_text(original_csv, encoding="utf-8")
    output_report = tmp_path / "out" / "summary.txt"

    exit_code = main([str(input_csv), str(output_report)])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.err == ""
    assert output_report.exists()
    assert input_csv.read_text(encoding="utf-8") == original_csv
    report = output_report.read_text(encoding="utf-8")
    assert "Усього записів: 3" in report
    assert "Відібрано записів: 2" in report
    assert "Найбільший показник: 145.50 (Електроенергія, день, 2026-09-01)" in report


def test_lab07_cli_broken_csv_returns_nonzero(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Перевіряє повернення коду 2 і повідомлення в stderr без traceback."""
    broken_csv = tmp_path / "broken.csv"
    broken_csv.write_text(
        "meter,date,value,tariff\nВода,2026-09-02,-10.0,30.50\n",
        encoding="utf-8",
    )
    output_report = tmp_path / "should_not_exist.txt"

    exit_code = main([str(broken_csv), str(output_report)])
    captured = capsys.readouterr()

    assert exit_code == 2
    assert not output_report.exists()
    assert "Помилка даних:" in captured.err
    assert "Рядок 2" in captured.err
    assert "Traceback" not in captured.err


def test_lab07_cli_version_flag(capsys: pytest.CaptureFixture[str]) -> None:
    """Перевіряє вивід версії пакета прапорцем --version."""
    with pytest.raises(SystemExit) as exc_info:
        main(["--version"])
    captured = capsys.readouterr()

    assert exc_info.value.code == 0
    assert f"kzp-lab07 {__version__}" in captured.out
