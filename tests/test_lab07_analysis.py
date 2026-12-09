"""Тести поліморфного модуля analysis ЛР7 (Protocol, duck typing, порожній вхід)."""

import pytest

from kzp_lab07.analysis import (
    DEFAULT_THRESHOLD,
    highest_cost_reading,
    make_summary,
    max_reading,
    meter_costs,
    meter_totals,
    select_above_threshold,
    total_consumption_cost,
    unique_meters,
)
from kzp_lab07.models import ElectricityReading, Reading, WaterReading


def _sample_readings() -> list[Reading]:
    """Повертає набір об'єктів обох підтипів і базового класу з дублікатами та межами."""
    return [
        ElectricityReading("Електроенергія, день", "2026-09-01", 145.5, 4.32, zone_factor=1.0),
        ElectricityReading("Електроенергія, день", "2026-09-15", 62.5, 4.32, zone_factor=1.0),
        WaterReading("Вода", "2026-09-02", 12.3, 30.50, drainage_fee=0.0),
        WaterReading("Вода", "2026-09-16", 20.0, 30.50, drainage_fee=0.0),
        Reading("Газ", "2026-09-03", 45.0, 7.96),
        Reading("Газ", "2026-09-18", 0.0, 7.96),
        Reading("Опалення", "2026-09-10", 35.2, 18.40),
    ]


def test_polymorphic_analysis_works_across_subtypes_and_duck_typing() -> None:
    """Перевіряє спільні функції аналізу на підтипах і сторонньому duck-typed об'єкті."""

    class CustomHeatReading:
        """Сторонній об'єкт без наслідування від Reading."""

        meter = "Тепловий насос"
        date = "2026-09-22"
        value = 50.0
        tariff = 10.0

        def cost(self) -> float:
            return 750.0

    mixed = [
        ElectricityReading("Електроенергія, ніч", "2026-09-01", 100.0, 4.0, zone_factor=0.5),
        WaterReading("Вода", "2026-09-02", 30.0, 20.0, drainage_fee=50.0),
        CustomHeatReading(),
    ]

    assert total_consumption_cost(mixed) == pytest.approx(200.0 + 650.0 + 750.0)
    assert meter_costs(mixed) == {
        "Вода": pytest.approx(650.0),
        "Електроенергія, ніч": pytest.approx(200.0),
        "Тепловий насос": pytest.approx(750.0),
    }
    top_cost = highest_cost_reading(mixed)
    assert top_cost is not None
    assert top_cost.meter == "Тепловий насос"
    assert top_cost.cost() == pytest.approx(750.0)

    summary = make_summary(mixed, threshold=20.0)
    assert summary.total_count == 3
    assert summary.selected_count == 3
    assert summary.consumption_cost == pytest.approx(1600.0)


def test_empty_input_behavior() -> None:
    """Перевіряє коректну поведінку аналізу на порожньому списку об'єктів."""
    assert select_above_threshold([]) == []
    assert unique_meters([]) == set()
    assert meter_totals([]) == {}
    assert meter_costs([]) == {}
    assert total_consumption_cost([]) == 0.0
    assert max_reading([]) is None
    assert highest_cost_reading([]) is None

    summary = make_summary([], threshold=DEFAULT_THRESHOLD)
    assert summary.total_count == 0
    assert summary.selected_count == 0
    assert summary.all_meters == frozenset()
    assert summary.meters == frozenset()
    assert summary.meter_totals == ()
    assert summary.meter_costs == ()
    assert summary.consumption_cost == 0.0
    assert summary.max_reading is None


def test_make_summary_on_variant_sample_matches_expected_metrics() -> None:
    """Перевіряє підсумок ReportSummary на контрольному наборі варіанта 9."""
    summary = make_summary(_sample_readings(), threshold=DEFAULT_THRESHOLD)

    assert summary.total_count == 7
    assert summary.selected_count == 4
    assert summary.all_meters == frozenset({"Вода", "Газ", "Електроенергія, день", "Опалення"})
    assert summary.meters == frozenset({"Газ", "Електроенергія, день", "Опалення"})
    assert summary.meter_totals_map() == {
        "Газ": pytest.approx(45.0),
        "Електроенергія, день": pytest.approx(208.0),
        "Опалення": pytest.approx(35.2),
    }
    assert summary.consumption_cost == pytest.approx(1904.44)
    assert summary.max_reading is not None
    assert summary.max_reading.value == pytest.approx(145.5)
