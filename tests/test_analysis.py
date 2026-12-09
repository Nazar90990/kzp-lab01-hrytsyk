"""Тести функцій аналізу комунальних показників (варіант 9)."""

import pytest

from kzp_lab06.analysis import (
    DEFAULT_THRESHOLD,
    make_summary,
    max_reading,
    meter_totals,
    select_above_threshold,
    total_consumption_cost,
    unique_meters,
)


def _sample_records() -> list[dict[str, object]]:
    """Повертає набір записів із дублікатами, межовим значенням і полем з комою."""
    return [
        {"meter": "Електроенергія, день", "date": "2026-09-01", "value": 145.5, "tariff": 4.32},
        {"meter": "Електроенергія, день", "date": "2026-09-15", "value": 62.5, "tariff": 4.32},
        {"meter": "Вода", "date": "2026-09-02", "value": 12.3, "tariff": 30.50},
        {"meter": "Вода", "date": "2026-09-16", "value": 20.0, "tariff": 30.50},
        {"meter": "Газ", "date": "2026-09-03", "value": 45.0, "tariff": 7.96},
        {"meter": "Газ", "date": "2026-09-18", "value": 0.0, "tariff": 7.96},
        {"meter": "Опалення", "date": "2026-09-10", "value": 35.2, "tariff": 18.40},
    ]


def test_select_above_threshold_excludes_boundary_and_zero() -> None:
    """Перевіряє строгу умову відбору value > threshold на граничному (20.0) і нульовому записі."""
    selected = select_above_threshold(_sample_records(), threshold=DEFAULT_THRESHOLD)

    assert len(selected) == 4
    assert [record["value"] for record in selected] == [145.5, 62.5, 45.0, 35.2]


def test_unique_meters_deduplicates_names() -> None:
    """Перевіряє формування множини унікальних лічильників за наявності дублікатів."""
    assert unique_meters(_sample_records()) == {
        "Електроенергія, день",
        "Вода",
        "Газ",
        "Опалення",
    }


def test_meter_totals_are_deterministic_and_summed_by_meter() -> None:
    """Перевіряє обчислення сум за лічильником у відсортованому порядку ключів."""
    records = [
        {"meter": "Газ", "date": "2026-09-03", "value": 45.0, "tariff": 7.96},
        {"meter": "Вода", "date": "2026-09-02", "value": 10.0, "tariff": 30.5},
        {"meter": "Вода", "date": "2026-09-16", "value": 2.5, "tariff": 30.5},
    ]

    totals = meter_totals(records)

    assert list(totals.keys()) == ["Вода", "Газ"]
    assert totals == {"Вода": 12.5, "Газ": 45.0}


def test_empty_input_returns_empty_collections_and_zero_cost() -> None:
    """Перевіряє поведінку функцій аналізу на порожньому списку записів."""
    assert select_above_threshold([]) == []
    assert unique_meters([]) == set()
    assert meter_totals([]) == {}
    assert total_consumption_cost([]) == 0.0
    assert max_reading([]) is None


def test_single_record_analysis() -> None:
    """Перевіряє крайовий випадок одного запису."""
    records = [{"meter": "Вода", "date": "2026-09-02", "value": 25.0, "tariff": 30.0}]
    summary = make_summary(records, threshold=20.0)

    assert summary["total_count"] == 1
    assert summary["selected_count"] == 1
    assert summary["meters"] == {"Вода"}
    assert summary["meter_totals"] == {"Вода": 25.0}
    assert summary["consumption_cost"] == pytest.approx(750.0)
    assert summary["max_reading"] == records[0]


def test_make_summary_accepts_default_args_and_kwargs() -> None:
    """Перевіряє типовий параметр threshold, *metrics (*args) та **labels (**kwargs)."""
    summary = make_summary(
        _sample_records(),
        "value",
        "cost",
        value="Сумарне споживання",
        cost="Вартість споживання",
    )

    assert summary["threshold"] == DEFAULT_THRESHOLD
    assert summary["total_count"] == 7
    assert summary["selected_count"] == 4
    assert summary["meters"] == {"Електроенергія, день", "Газ", "Опалення"}
    assert summary["Сумарне споживання"] == pytest.approx(288.2)
    expected_cost = 145.5 * 4.32 + 62.5 * 4.32 + 45.0 * 7.96 + 35.2 * 18.40
    assert summary["Вартість споживання"] == pytest.approx(expected_cost)
    assert summary["consumption_cost"] == pytest.approx(expected_cost)
    assert summary["max_reading"]["value"] == 145.5


def test_make_summary_empty_selection_keeps_metrics_as_zero() -> None:
    """Перевіряє, що порожній результат відбору зберігає метрики зі значенням 0.0."""
    summary = make_summary(
        _sample_records(),
        "value",
        "cost",
        threshold=500.0,
        value="Сума",
        cost="Вартість",
    )

    assert summary["total_count"] == 7
    assert summary["selected_count"] == 0
    assert summary["meters"] == set()
    assert summary["meter_totals"] == {}
    assert summary["max_reading"] is None
    assert summary["Сума"] == 0.0
    assert summary["Вартість"] == 0.0


def test_make_summary_unknown_metric_raises_value_error() -> None:
    """Перевіряє явну відмову ValueError для невідомої назви метрики."""
    with pytest.raises(ValueError, match="Невідома метрика"):
        make_summary(_sample_records(), "nonexistent_field")
