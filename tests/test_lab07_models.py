"""Тести об'єктної моделі ЛР7: @property, setter, @dataclass(frozen=True), dunder, підтипи."""

import dataclasses
import math

import pytest

from kzp_lab07.models import (
    BillableReading,
    ElectricityReading,
    Reading,
    ReportSummary,
    WaterReading,
)


def test_reading_setter_valid_zero_boundary_and_invalid_values() -> None:
    """Перевіряє setter-и Reading на коректному, нульовому, граничному та помилковому значеннях."""
    reading = Reading("  Газ  ", "2026-09-03", 45.0, 7.96)
    assert reading.meter == "Газ"
    assert reading.date == "2026-09-03"
    assert reading.value == 45.0
    assert reading.tariff == 7.96

    # Нульові та граничні значення допустимі
    reading.value = 0.0
    reading.tariff = 0.0
    assert reading.value == 0.0
    assert reading.tariff == 0.0
    assert reading.cost() == 0.0

    # Помилкові значення відхиляються
    with pytest.raises(ValueError, match="value"):
        reading.value = -0.01
    with pytest.raises(ValueError, match="value"):
        reading.value = math.nan
    with pytest.raises(ValueError, match="value"):
        reading.value = math.inf
    with pytest.raises(ValueError, match="value"):
        reading.value = True
    with pytest.raises(ValueError, match="tariff"):
        reading.tariff = -1.0
    with pytest.raises(ValueError, match="meter"):
        reading.meter = "   "
    with pytest.raises(ValueError, match="date"):
        reading.date = "2026-13-40"
    with pytest.raises(ValueError, match="date"):
        reading.date = "2026-9-1"


def test_subtypes_have_different_cost_formulas_and_setters() -> None:
    """Перевіряє різні поліморфні формули cost() та інваріанти підтипів."""
    electricity = ElectricityReading("Електроенергія, ніч", "2026-09-01", 100.0, 4.32, 0.5)
    water = WaterReading("Вода", "2026-09-01", 100.0, 4.32, drainage_fee=48.0)

    assert electricity.cost() == pytest.approx(216.0)
    assert water.cost() == pytest.approx(480.0)
    assert electricity.cost() != water.cost()

    # Граничні й помилкові значення специфічних властивостей підтипів
    water.drainage_fee = 0.0
    assert water.drainage_fee == 0.0
    with pytest.raises(ValueError, match="drainage_fee"):
        water.drainage_fee = -5.0

    electricity.zone_factor = 1.5
    assert electricity.cost() == pytest.approx(648.0)
    with pytest.raises(ValueError, match="zone_factor"):
        electricity.zone_factor = 0.0
    with pytest.raises(ValueError, match="zone_factor"):
        electricity.zone_factor = -0.5


def test_dunder_str_repr_eq_and_ordering() -> None:
    """Перевіряє __str__, __repr__, __eq__ (включно з NotImplemented) та __lt__."""
    first = ElectricityReading("Електроенергія, день", "2026-09-01", 100.0, 4.32, 1.0)
    duplicate = ElectricityReading("Електроенергія, день", "2026-09-01", 100.0, 4.32, 1.0)
    other_subtype = WaterReading("Електроенергія, день", "2026-09-01", 100.0, 4.32, 0.0)
    smaller = WaterReading("Вода", "2026-09-02", 20.0, 30.50, 0.0)

    assert first == duplicate
    assert first != other_subtype
    assert (first == "не показник") is False
    assert first.__eq__("не показник") is NotImplemented
    assert first.__lt__("не показник") is NotImplemented

    assert smaller < first
    assert sorted([first, smaller]) == [smaller, first]

    assert "Електроенергія, день" in str(first)
    assert "432.00 грн" in str(first)
    assert "ElectricityReading(" in repr(first)
    assert "zone_factor=1.0" in repr(first)
    assert "WaterReading(" in repr(smaller)
    assert "drainage_fee=0.0" in repr(smaller)


def test_report_summary_dataclass_is_frozen_and_comparable() -> None:
    """Перевіряє незмінність (FrozenInstanceError) та порівняння ReportSummary."""
    top = ElectricityReading("Електроенергія, день", "2026-09-01", 145.5, 4.32)
    summary_a = ReportSummary(
        total_count=2,
        selected_count=1,
        threshold=20.0,
        all_meters=frozenset({"Вода", "Електроенергія, день"}),
        meters=frozenset({"Електроенергія, день"}),
        meter_totals=(("Електроенергія, день", 145.5),),
        meter_costs=(("Електроенергія, день", 628.56),),
        consumption_cost=628.56,
        max_reading=top,
    )
    summary_b = ReportSummary(
        total_count=2,
        selected_count=1,
        threshold=20.0,
        all_meters=frozenset({"Вода", "Електроенергія, день"}),
        meters=frozenset({"Електроенергія, день"}),
        meter_totals=(("Електроенергія, день", 145.5),),
        meter_costs=(("Електроенергія, день", 628.56),),
        consumption_cost=628.56,
        max_reading=ElectricityReading("Електроенергія, день", "2026-09-01", 145.5, 4.32),
    )

    assert summary_a == summary_b
    assert summary_a.meter_totals_map() == {"Електроенергія, день": 145.5}
    assert summary_a.meter_costs_map() == {"Електроенергія, день": 628.56}

    with pytest.raises(dataclasses.FrozenInstanceError):
        summary_a.total_count = 10  # type: ignore[misc]


def test_protocol_runtime_check_accepts_subtypes_and_duck_typed_object() -> None:
    """Перевіряє, що Protocol приймає підтипи Reading і сторонній duck-typed клас."""

    class CustomSolarReading:
        """Сторонній клас без спадкування від Reading для перевірки duck typing."""

        def __init__(self) -> None:
            self._meter = "Сонячна панель"
            self._date = "2026-09-20"
            self._value = 50.0
            self._tariff = 5.0

        @property
        def meter(self) -> str:
            return self._meter

        @property
        def date(self) -> str:
            return self._date

        @property
        def value(self) -> float:
            return self._value

        @property
        def tariff(self) -> float:
            return self._tariff

        def cost(self) -> float:
            return self._value * self._tariff * 0.8

    assert isinstance(
        ElectricityReading("Електроенергія", "2026-09-01", 10.0, 4.0), BillableReading
    )
    assert isinstance(WaterReading("Вода", "2026-09-01", 10.0, 30.0), BillableReading)
    assert isinstance(CustomSolarReading(), BillableReading)
