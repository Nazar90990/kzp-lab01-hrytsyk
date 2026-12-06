"""Тести детермінованого форматування та запису UTF-8 звіту."""

from pathlib import Path

from kzp_lab06.analysis import make_summary
from kzp_lab06.reporting import format_report, write_report


def test_format_report_is_deterministic_regardless_of_input_order() -> None:
    """Перевіряє, що різний порядок рядків дає посимвольно однаковий звіт."""
    records_a = [
        {"meter": "Опалення", "date": "2026-09-10", "value": 35.2, "tariff": 18.40},
        {"meter": "Газ", "date": "2026-09-03", "value": 45.0, "tariff": 7.96},
        {"meter": "Електроенергія, день", "date": "2026-09-01", "value": 145.5, "tariff": 4.32},
    ]
    records_b = list(reversed(records_a))

    report_a = format_report(make_summary(records_a, threshold=20.0))
    report_b = format_report(make_summary(records_b, threshold=20.0))

    assert report_a == report_b
    assert "Вартість споживання: 1634.44 грн" in report_a
    assert "Найбільший показник: 145.50 (Електроенергія, день, 2026-09-01)" in report_a


def test_format_report_for_empty_records() -> None:
    """Перевіряє коректне форматування звіту для порожнього набору записів."""
    report = format_report(make_summary([], threshold=20.0))

    assert "Усього записів: 0" in report
    assert "Відібрано записів: 0" in report
    assert "Унікальні лічильники (усі): немає" in report
    assert "Найбільший показник: немає" in report
    assert "  немає даних" in report


def test_write_report_creates_parent_directory_and_writes_utf8(tmp_path: Path) -> None:
    """Перевіряє створення каталогу, запис через with і читання UTF-8 тексту."""
    output_file = tmp_path / "nested" / "summary.txt"
    content = "Звіт: комунальні показники\nСума: 100.00\n"

    write_report(output_file, content)

    assert output_file.exists()
    assert output_file.read_text(encoding="utf-8") == content
