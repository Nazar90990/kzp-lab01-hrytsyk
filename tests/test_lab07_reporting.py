"""Тести форматування, еквівалентності з ЛР6 і контекстного менеджера ReportWriter."""

from pathlib import Path

import pytest

from kzp_lab06.analysis import make_summary as lab06_make_summary
from kzp_lab06.loader import load_records as lab06_load_records
from kzp_lab06.reporting import format_report as lab06_format_report
from kzp_lab07.analysis import make_summary as lab07_make_summary
from kzp_lab07.loader import load_readings as lab07_load_readings
from kzp_lab07.models import ElectricityReading, Reading, WaterReading
from kzp_lab07.reporting import ReportWriter, format_report as lab07_format_report, write_report


def test_lab07_report_is_character_equivalent_to_lab06_on_control_csv() -> None:
    """Доводить посимвольну еквівалентність звітів ЛР6 (словники) та ЛР7 (об'єкти)."""
    control_csv = Path(__file__).resolve().parents[1] / "data" / "utility_readings.csv"

    old_report = lab06_format_report(lab06_make_summary(lab06_load_records(control_csv)))
    new_report = lab07_format_report(lab07_make_summary(lab07_load_readings(control_csv)))

    assert new_report == old_report


def test_format_report_is_deterministic_regardless_of_order() -> None:
    """Перевіряє детермінованість звіту незалежно від порядку об'єктів."""
    readings_a = [
        Reading("Опалення", "2026-09-10", 35.2, 18.40),
        WaterReading("Вода", "2026-09-02", 25.0, 30.50),
        ElectricityReading("Електроенергія, день", "2026-09-01", 145.5, 4.32),
    ]
    readings_b = list(reversed(readings_a))

    assert lab07_format_report(lab07_make_summary(readings_a)) == lab07_format_report(
        lab07_make_summary(readings_b)
    )


def test_report_writer_context_manager_closes_on_exception(tmp_path: Path) -> None:
    """Перевіряє, що власний контекстний менеджер закриває файл навіть під час винятку."""
    target = tmp_path / "nested" / "aborted.txt"
    writer = ReportWriter(target)
    assert writer.closed is True

    with pytest.raises(RuntimeError, match="імітована помилка"), writer as active:
        assert active.closed is False
        active.write("Частковий запис\n")
        raise RuntimeError("імітована помилка")

    assert writer.closed is True
    assert target.read_text(encoding="utf-8") == "Частковий запис\n"

    with pytest.raises(RuntimeError, match="закритий"):
        writer.write("Після виходу")


def test_write_report_writes_utf8_file(tmp_path: Path) -> None:
    """Перевіряє запис UTF-8 звіту функцією write_report."""
    target = tmp_path / "out" / "report.txt"
    text = "Звіт: комунальні показники (варіант 9)\n"

    write_report(target, text)

    assert target.read_text(encoding="utf-8") == text
