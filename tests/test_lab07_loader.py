"""Тести модуля loader ЛР7: фабрика підтипів і контекст помилок із номером рядка."""

from pathlib import Path

import pytest

from kzp_lab07.errors import DataError
from kzp_lab07.loader import load_readings
from kzp_lab07.models import ElectricityReading, Reading, WaterReading


def test_load_readings_builds_subtypes_and_handles_duplicates(tmp_path: Path) -> None:
    """Перевіряє створення ElectricityReading, WaterReading і базового Reading із CSV."""
    csv_file = tmp_path / "readings.csv"
    csv_file.write_text(
        "meter,date,value,tariff\n"
        '"Електроенергія, день",2026-09-01,145.5,4.32\n'
        '"Електроенергія, ніч",2026-09-02,80.0,4.32\n'
        "Вода,2026-09-02,12.3,30.50\n"
        "Вода,2026-09-02,12.3,30.50\n"
        "Газ,2026-09-03,45.0,7.96\n"
        "Опалення,2026-09-10,0.0,18.40\n",
        encoding="utf-8",
    )

    readings = load_readings(csv_file)

    assert len(readings) == 6
    assert isinstance(readings[0], ElectricityReading)
    assert readings[0].zone_factor == 1.0
    assert isinstance(readings[1], ElectricityReading)
    assert readings[1].zone_factor == 0.5
    assert isinstance(readings[2], WaterReading)
    assert readings[2] == readings[3]
    assert type(readings[4]) is Reading
    assert readings[5].value == 0.0


def test_load_readings_empty_data_with_header_returns_empty_list(tmp_path: Path) -> None:
    """Перевіряє, що CSV лише із заголовком повертає порожній список."""
    csv_file = tmp_path / "empty.csv"
    csv_file.write_text("meter,date,value,tariff\n", encoding="utf-8")

    assert load_readings(csv_file) == []


def test_load_readings_completely_empty_file_raises_data_error(tmp_path: Path) -> None:
    """Перевіряє відхилення порожнього файлу без заголовка."""
    csv_file = tmp_path / "blank.csv"
    csv_file.write_text("", encoding="utf-8")

    with pytest.raises(DataError, match="заголовок"):
        load_readings(csv_file)


def test_load_readings_invalid_row_reports_row_number_and_preserves_cause(tmp_path: Path) -> None:
    """Перевіряє контекст номера рядка й збереження __cause__ для помилок моделі та парсингу."""
    bad_number = tmp_path / "bad_number.csv"
    bad_number.write_text(
        "meter,date,value,tariff\nВода,2026-09-02,помилка,30.50\n",
        encoding="utf-8",
    )
    with pytest.raises(DataError, match="Рядок 2.*value") as num_exc:
        load_readings(bad_number)
    assert isinstance(num_exc.value.__cause__, ValueError)

    negative = tmp_path / "negative.csv"
    negative.write_text(
        "meter,date,value,tariff\nВода,2026-09-02,10.0,30.50\nГаз,2026-09-03,-5.0,7.96\n",
        encoding="utf-8",
    )
    with pytest.raises(DataError, match="Рядок 3.*value.*від'ємним") as neg_exc:
        load_readings(negative)
    assert isinstance(neg_exc.value.__cause__, ValueError)

    bad_date = tmp_path / "bad_date.csv"
    bad_date.write_text(
        "meter,date,value,tariff\nГаз,2026-13-40,10.0,7.96\n",
        encoding="utf-8",
    )
    with pytest.raises(DataError, match="Рядок 2.*date") as date_exc:
        load_readings(bad_date)
    assert isinstance(date_exc.value.__cause__, ValueError)


def test_load_readings_missing_file_preserves_oserror(tmp_path: Path) -> None:
    """Перевіряє обгортання OSError у DataError без втрати першопричини."""
    with pytest.raises(DataError, match="Не вдалося прочитати") as exc_info:
        load_readings(tmp_path / "missing.csv")
    assert isinstance(exc_info.value.__cause__, OSError)
