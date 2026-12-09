"""Поліморфний аналіз комунальних показників через протокол BillableReading (варіант 9)."""

from collections.abc import Iterable, Sequence

from .models import BillableReading, ReportSummary

DEFAULT_THRESHOLD: float = 20.0


def select_above_threshold(
    readings: Iterable[BillableReading],
    threshold: float = DEFAULT_THRESHOLD,
) -> list[BillableReading]:
    """Відбирає показники, у яких споживання строго перевищує поріг (value > threshold)."""
    return [reading for reading in readings if reading.value > threshold]


def unique_meters(readings: Iterable[BillableReading]) -> set[str]:
    """Повертає множину унікальних назв лічильників."""
    return {reading.meter for reading in readings}


def meter_totals(readings: Sequence[BillableReading]) -> dict[str, float]:
    """Обчислює сумарне споживання (value) за кожним лічильником у відсортованому порядку."""
    meters = unique_meters(readings)
    return {
        meter: sum(reading.value for reading in readings if reading.meter == meter)
        for meter in sorted(meters)
    }


def meter_costs(readings: Sequence[BillableReading]) -> dict[str, float]:
    """Обчислює сумарні витрати (cost()) за кожним лічильником через спільний протокол."""
    meters = unique_meters(readings)
    return {
        meter: sum(reading.cost() for reading in readings if reading.meter == meter)
        for meter in sorted(meters)
    }


def total_consumption_cost(readings: Iterable[BillableReading]) -> float:
    """Обчислює загальну вартість споживання поліморфно через reading.cost()."""
    return sum(reading.cost() for reading in readings)


def max_reading(readings: Sequence[BillableReading]) -> BillableReading | None:
    """Повертає показник із найбільшим обсягом споживання або None для порожнього входу."""
    return max(
        readings,
        key=lambda reading: (reading.value, reading.date, reading.meter),
        default=None,
    )


def highest_cost_reading(readings: Sequence[BillableReading]) -> BillableReading | None:
    """Повертає показник із найбільшою поліморфною вартістю cost() або None."""
    return max(
        readings,
        key=lambda reading: (reading.cost(), reading.date, reading.meter),
        default=None,
    )


def make_summary(
    readings: Sequence[BillableReading],
    threshold: float = DEFAULT_THRESHOLD,
) -> ReportSummary:
    """Формує незмінний підсумок ReportSummary без перевірки конкретних підтипів."""
    selected = select_above_threshold(readings, threshold=threshold)
    totals = meter_totals(selected)
    costs = meter_costs(selected)
    return ReportSummary(
        total_count=len(readings),
        selected_count=len(selected),
        threshold=threshold,
        all_meters=frozenset(unique_meters(readings)),
        meters=frozenset(unique_meters(selected)),
        meter_totals=tuple(totals.items()),
        meter_costs=tuple(costs.items()),
        consumption_cost=total_consumption_cost(selected),
        max_reading=max_reading(selected),
    )
