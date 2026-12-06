"""Тести CLI-інтерфейсу на успішному та помилковому сценаріях."""

from pathlib import Path

import pytest

from kzp_lab06.cli import main


def test_cli_success_creates_report_and_preserves_input(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Перевіряє успішний запуск CLI (код 0), створення звіту і незмінність вхідного CSV."""
    input_csv = tmp_path / "input.csv"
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
    report_text = output_report.read_text(encoding="utf-8")
    assert "Усього записів: 3" in report_text
    assert "Відібрано записів: 2" in report_text
    assert "Найбільший показник: 145.50 (Електроенергія, день, 2026-09-01)" in report_text


def test_cli_custom_threshold_empty_selection(tmp_path: Path) -> None:
    """Перевіряє сценарій порожнього відбору при високому порозі --threshold."""
    input_csv = tmp_path / "input.csv"
    input_csv.write_text(
        "meter,date,value,tariff\nВода,2026-09-02,12.3,30.50\n",
        encoding="utf-8",
    )
    output_report = tmp_path / "summary.txt"

    exit_code = main([str(input_csv), str(output_report), "--threshold", "100.0"])

    assert exit_code == 0
    report_text = output_report.read_text(encoding="utf-8")
    assert "Відібрано записів: 0" in report_text
    assert "Найбільший показник: немає" in report_text


def test_cli_broken_csv_returns_nonzero_and_writes_stderr(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Перевіряє повернення коду 2 і зрозуміле повідомлення в stderr без traceback."""
    broken_csv = tmp_path / "broken.csv"
    broken_csv.write_text(
        "meter,date,value,tariff\nГаз,2026-09-03,помилка,7.96\n",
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


def test_cli_missing_input_file_returns_nonzero(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Перевіряє код завершення 2 при відсутності вхідного файлу."""
    exit_code = main([str(tmp_path / "missing.csv"), str(tmp_path / "out.txt")])
    captured = capsys.readouterr()

    assert exit_code == 2
    assert "Помилка даних:" in captured.err
