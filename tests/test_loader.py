"""Тести завантаження, валідації та перетворення CSV у модулі loader."""

from pathlib import Path

import pytest

from kzp_lab06.errors import DataError
from kzp_lab06.loader import load_records


def test_load_records_valid_csv_with_comma_and_duplicates(tmp_path: Path) -> None:
    """Перевіряє коректне читання CSV, поля з комою, дублікатів і перетворення типів."""
    csv_file = tmp_path / "valid.csv"
    csv_file.write_text(
        "meter,date,value,tariff\n"
        '"Електроенергія, день",2026-09-01,145.5,4.32\n'
        '"Електроенергія, день",2026-09-15,0.0,4.32\n'
        "Вода,2026-09-02,12.3,30.50\n",
        encoding="utf-8",
    )

    records = load_records(csv_file)

    assert len(records) == 3
    assert records[0] == {
        "meter": "Електроенергія, день",
        "date": "2026-09-01",
        "value": 145.5,
        "tariff": 4.32,
    }
    assert records[1]["value"] == 0.0
    assert isinstance(records[2]["value"], float)
    assert isinstance(records[2]["tariff"], float)


def test_load_records_empty_data_with_valid_header(tmp_path: Path) -> None:
    """Перевіряє правило для порожнього CSV із коректним заголовком: повертається []."""
    csv_file = tmp_path / "empty_rows.csv"
    csv_file.write_text("meter,date,value,tariff\n", encoding="utf-8")

    assert load_records(csv_file) == []


def test_load_records_completely_empty_file_raises_data_error(tmp_path: Path) -> None:
    """Перевіряє відхилення повністю порожнього файлу без заголовка."""
    csv_file = tmp_path / "blank.csv"
    csv_file.write_text("", encoding="utf-8")

    with pytest.raises(DataError, match="заголовок"):
        load_records(csv_file)


def test_load_records_missing_column_in_header_raises_data_error(tmp_path: Path) -> None:
    """Перевіряє виявлення відсутнього обов'язкового стовпця в заголовку."""
    csv_file = tmp_path / "missing_col.csv"
    csv_file.write_text("meter,date,value\nВода,2026-09-02,10.0\n", encoding="utf-8")

    with pytest.raises(DataError, match="tariff"):
        load_records(csv_file)


def test_load_records_missing_value_in_row_reports_row_number(tmp_path: Path) -> None:
    """Перевіряє виявлення відсутнього значення в рядку з номером рядка та полем."""
    csv_file = tmp_path / "missing_value.csv"
    csv_file.write_text(
        "meter,date,value,tariff\nВода,2026-09-02,10.0,30.50\nГаз,2026-09-03,45.0\n",
        encoding="utf-8",
    )

    with pytest.raises(DataError, match="Рядок 3.*tariff"):
        load_records(csv_file)


def test_load_records_empty_text_field_raises_data_error(tmp_path: Path) -> None:
    """Перевіряє відхилення порожнього текстового поля meter."""
    csv_file = tmp_path / "empty_meter.csv"
    csv_file.write_text("meter,date,value,tariff\n   ,2026-09-02,10.0,30.50\n", encoding="utf-8")

    with pytest.raises(DataError, match="Рядок 2.*meter"):
        load_records(csv_file)


def test_load_records_extra_columns_in_row_raises_data_error(tmp_path: Path) -> None:
    """Перевіряє виявлення пошкодженого CSV із зайвими стовпцями у рядку."""
    csv_file = tmp_path / "extra_col.csv"
    csv_file.write_text(
        "meter,date,value,tariff\nВода,2026-09-02,10.0,30.50,зайве\n",
        encoding="utf-8",
    )

    with pytest.raises(DataError, match="Рядок 2.*зайві стовпці"):
        load_records(csv_file)


def test_load_records_invalid_number_preserves_cause_and_row_number(tmp_path: Path) -> None:
    """Перевіряє повідомлення з номером рядка та збереження __cause__ для нечислового поля."""
    csv_file = tmp_path / "bad_number.csv"
    csv_file.write_text(
        "meter,date,value,tariff\nВода,2026-09-02,помилка,30.50\n",
        encoding="utf-8",
    )

    with pytest.raises(DataError, match="Рядок 2.*value") as exc_info:
        load_records(csv_file)

    assert isinstance(exc_info.value.__cause__, ValueError)


def test_load_records_negative_value_raises_data_error(tmp_path: Path) -> None:
    """Перевіряє заборону від'ємних значень споживання."""
    csv_file = tmp_path / "negative.csv"
    csv_file.write_text(
        "meter,date,value,tariff\nГаз,2026-09-03,-5.0,7.96\n",
        encoding="utf-8",
    )

    with pytest.raises(DataError, match="Рядок 2.*value.*від'ємним"):
        load_records(csv_file)


def test_load_records_non_finite_tariff_raises_data_error(tmp_path: Path) -> None:
    """Перевіряє відхилення NaN/Inf у числових полях."""
    csv_file = tmp_path / "nan_tariff.csv"
    csv_file.write_text(
        "meter,date,value,tariff\nГаз,2026-09-03,10.0,nan\n",
        encoding="utf-8",
    )

    with pytest.raises(DataError, match="Рядок 2.*tariff.*скінченним"):
        load_records(csv_file)


def test_load_records_invalid_date_preserves_cause(tmp_path: Path) -> None:
    """Перевіряє відхилення некоректної дати зі збереженням першопричини."""
    csv_file = tmp_path / "bad_date.csv"
    csv_file.write_text(
        "meter,date,value,tariff\nГаз,2026-13-40,10.0,7.96\n",
        encoding="utf-8",
    )

    with pytest.raises(DataError, match="Рядок 2.*date") as exc_info:
        load_records(csv_file)

    assert isinstance(exc_info.value.__cause__, ValueError)


def test_load_records_missing_file_preserves_oserror_cause(tmp_path: Path) -> None:
    """Перевіряє обгортання OSError у DataError зі збереженням першопричини."""
    missing_file = tmp_path / "does_not_exist.csv"

    with pytest.raises(DataError, match="Не вдалося прочитати") as exc_info:
        load_records(missing_file)

    assert isinstance(exc_info.value.__cause__, OSError)
