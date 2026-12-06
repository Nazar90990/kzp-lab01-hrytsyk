"""Аналіз типізованих записів комунальних показників (варіант 9)."""

from collections.abc import Iterable

DEFAULT_THRESHOLD: float = 20.0
KNOWN_METRICS: frozenset[str] = frozenset({"value", "tariff", "cost"})


def select_above_threshold(
    records: Iterable[dict[str, object]],
    threshold: float = DEFAULT_THRESHOLD,
) -> list[dict[str, object]]:
    """Відбирає записи, у яких споживання строго перевищує поріг (value > threshold)."""
    return [record for record in records if float(record["value"]) > threshold]


def unique_meters(records: Iterable[dict[str, object]]) -> set[str]:
    """Повертає множину унікальних назв лічильників."""
    return {str(record["meter"]) for record in records}


def meter_totals(records: list[dict[str, object]]) -> dict[str, float]:
    """Обчислює сумарне споживання (value) за кожним лічильником у стабільному порядку."""
    meters = unique_meters(records)
    return {
        meter: sum(float(record["value"]) for record in records if record["meter"] == meter)
        for meter in sorted(meters)
    }


def total_consumption_cost(records: Iterable[dict[str, object]]) -> float:
    """Обчислює загальну вартість споживання (сума value * tariff)."""
    return sum(float(record["value"]) * float(record["tariff"]) for record in records)


def max_reading(records: list[dict[str, object]]) -> dict[str, object] | None:
    """Повертає запис із найбільшим показником споживання або None для порожнього списку."""
    if not records:
        return None
    return max(
        records,
        key=lambda record: (
            float(record["value"]),
            str(record["date"]),
            str(record["meter"]),
        ),
    )


def make_summary(
    records: list[dict[str, object]],
    *metrics: str,
    threshold: float = DEFAULT_THRESHOLD,
    **labels: str,
) -> dict[str, object]:
    """Формує підсумок аналізу за варіантом 9 та обчислює додаткові метрики.

    Параметр ``threshold`` задає поріг відбору (``value > threshold``), ``*metrics`` —
    перелік числових метрик для підсумовування (``value``, ``tariff``, ``cost`` або
    числове поле запису), а ``**labels`` — користувацькі підписи для цих метрик.
    """
    selected = select_above_threshold(records, threshold=threshold)
    result: dict[str, object] = {
        "total_count": len(records),
        "selected_count": len(selected),
        "threshold": threshold,
        "all_meters": unique_meters(records),
        "meters": unique_meters(selected),
        "meter_totals": meter_totals(selected),
        "consumption_cost": total_consumption_cost(selected),
        "max_reading": max_reading(selected),
    }

    for metric in metrics:
        if metric == "cost":
            metric_value = total_consumption_cost(selected)
        else:
            is_known = metric in KNOWN_METRICS
            if records and any(metric not in record for record in records):
                raise ValueError(f"Невідома метрика: {metric}")
            if not records and not is_known:
                raise ValueError(f"Невідома метрика: {metric}")
            metric_value = sum(float(record[metric]) for record in selected)
        result[labels.get(metric, metric)] = metric_value

    return result
