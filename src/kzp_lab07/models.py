"""Об'єктна модель комунальних показників (варіант 9): класи, підтипи, Protocol, dataclass."""

from dataclasses import dataclass
from datetime import date as iso_date
import math
from typing import Protocol, runtime_checkable


def _validate_non_negative_float(raw: float, field_name: str) -> float:
    """Перевіряє, що значення є скінченним невід'ємним числом (не bool)."""
    if isinstance(raw, bool) or not isinstance(raw, int | float):
        raise ValueError(f"Поле {field_name} має бути числом")
    numeric = float(raw)
    if not math.isfinite(numeric):
        raise ValueError(f"Поле {field_name} має бути скінченним числом")
    if numeric < 0.0:
        raise ValueError(f"Поле {field_name} не може бути від'ємним")
    return numeric


def _validate_positive_float(raw: float, field_name: str) -> float:
    """Перевіряє, що значення є скінченним строго додатним числом (не bool)."""
    numeric = _validate_non_negative_float(raw, field_name)
    if numeric <= 0.0:
        raise ValueError(f"Поле {field_name} має бути додатним")
    return numeric


@runtime_checkable
class BillableReading(Protocol):
    """Протокол комунального показника з властивостями та поліморфною операцією cost()."""

    @property
    def meter(self) -> str:
        """Повертає назву лічильника."""
        ...

    @property
    def date(self) -> str:
        """Повертає дату зняття показника у форматі ISO YYYY-MM-DD."""
        ...

    @property
    def value(self) -> float:
        """Повертає обсяг споживання."""
        ...

    @property
    def tariff(self) -> float:
        """Повертає базовий тариф за одиницю споживання."""
        ...

    def cost(self) -> float:
        """Обчислює вартість споживання за правилом конкретного типу показника."""
        ...


class Reading:
    """Базовий комунальний показник із інкапсульованим перевіреним станом."""

    def __init__(self, meter: str, date: str, value: float, tariff: float) -> None:
        """Створює показник і перевіряє всі інваріанти через властивості."""
        self.meter = meter
        self.date = date
        self.value = value
        self.tariff = tariff

    @property
    def meter(self) -> str:
        """Повертає нормалізовану назву лічильника."""
        return self._meter

    @meter.setter
    def meter(self, new_meter: str) -> None:
        """Встановлює непорожню назву лічильника."""
        if not isinstance(new_meter, str):
            raise ValueError("Поле meter має бути рядком")
        cleaned = new_meter.strip()
        if not cleaned:
            raise ValueError("Поле meter не може бути порожнім")
        self._meter = cleaned

    @property
    def date(self) -> str:
        """Повертає дату показника у форматі ISO YYYY-MM-DD."""
        return self._date

    @date.setter
    def date(self, new_date: str) -> None:
        """Встановлює коректну дату у форматі ISO YYYY-MM-DD."""
        if not isinstance(new_date, str):
            raise ValueError("Поле date має бути рядком")
        cleaned = new_date.strip()
        if len(cleaned) != 10:
            raise ValueError("Поле date має бути у форматі YYYY-MM-DD")
        try:
            parsed = iso_date.fromisoformat(cleaned)
        except ValueError as error:
            raise ValueError(f"Поле date має некоректну дату '{cleaned}'") from error
        self._date = parsed.isoformat()

    @property
    def value(self) -> float:
        """Повертає обсяг споживання."""
        return self._value

    @value.setter
    def value(self, new_value: float) -> None:
        """Встановлює невід'ємний скінченний обсяг споживання."""
        self._value = _validate_non_negative_float(new_value, "value")

    @property
    def tariff(self) -> float:
        """Повертає тариф за одиницю споживання."""
        return self._tariff

    @tariff.setter
    def tariff(self, new_tariff: float) -> None:
        """Встановлює невід'ємний скінченний тариф."""
        self._tariff = _validate_non_negative_float(new_tariff, "tariff")

    def cost(self) -> float:
        """Обчислює базову вартість споживання як добуток value * tariff."""
        return self.value * self.tariff

    def __str__(self) -> str:
        """Повертає коротке людиночитне подання показника."""
        return (
            f"{self.meter} ({self.date}): "
            f"{self.value:.2f} × {self.tariff:.2f} = {self.cost():.2f} грн"
        )

    def __repr__(self) -> str:
        """Повертає діагностичне подання об'єкта для розробника."""
        return (
            f"{type(self).__name__}(meter={self.meter!r}, date={self.date!r}, "
            f"value={self.value!r}, tariff={self.tariff!r})"
        )

    def __eq__(self, other: object) -> bool:
        """Порівнює показники одного конкретного класу за повним станом."""
        if not isinstance(other, Reading):
            return NotImplemented
        return type(self) is type(other) and self.__dict__ == other.__dict__

    def __lt__(self, other: object) -> bool:
        """Визначає природне впорядкування за (value, date, meter)."""
        if not isinstance(other, Reading):
            return NotImplemented
        return (self.value, self.date, self.meter) < (other.value, other.date, other.meter)


class ElectricityReading(Reading):
    """Показник електроенергії з коефіцієнтом тарифної зони (наприклад, 0.5 для нічної)."""

    def __init__(
        self,
        meter: str,
        date: str,
        value: float,
        tariff: float,
        zone_factor: float = 1.0,
    ) -> None:
        """Створює показник електроенергії та перевіряє коефіцієнт тарифної зони."""
        super().__init__(meter, date, value, tariff)
        self.zone_factor = zone_factor

    @property
    def zone_factor(self) -> float:
        """Повертає коефіцієнт тарифної зони."""
        return self._zone_factor

    @zone_factor.setter
    def zone_factor(self, new_factor: float) -> None:
        """Встановлює строго додатний скінченний коефіцієнт тарифної зони."""
        self._zone_factor = _validate_positive_float(new_factor, "zone_factor")

    def cost(self) -> float:
        """Обчислює вартість електроенергії з урахуванням тарифної зони."""
        return self.value * self.tariff * self.zone_factor

    def __repr__(self) -> str:
        """Повертає діагностичне подання показника електроенергії."""
        return (
            f"{type(self).__name__}(meter={self.meter!r}, date={self.date!r}, "
            f"value={self.value!r}, tariff={self.tariff!r}, zone_factor={self.zone_factor!r})"
        )


class WaterReading(Reading):
    """Показник водопостачання з фіксованою абонентською платою за водовідведення."""

    def __init__(
        self,
        meter: str,
        date: str,
        value: float,
        tariff: float,
        drainage_fee: float = 0.0,
    ) -> None:
        """Створює показник водопостачання та перевіряє плату за водовідведення."""
        super().__init__(meter, date, value, tariff)
        self.drainage_fee = drainage_fee

    @property
    def drainage_fee(self) -> float:
        """Повертає додаткову плату за водовідведення."""
        return self._drainage_fee

    @drainage_fee.setter
    def drainage_fee(self, new_fee: float) -> None:
        """Встановлює невід'ємну скінченну плату за водовідведення."""
        self._drainage_fee = _validate_non_negative_float(new_fee, "drainage_fee")

    def cost(self) -> float:
        """Обчислює вартість водопостачання з урахуванням плати за водовідведення."""
        return self.value * self.tariff + self.drainage_fee

    def __repr__(self) -> str:
        """Повертає діагностичне подання показника водопостачання."""
        return (
            f"{type(self).__name__}(meter={self.meter!r}, date={self.date!r}, "
            f"value={self.value!r}, tariff={self.tariff!r}, drainage_fee={self.drainage_fee!r})"
        )


@dataclass(frozen=True)
class ReportSummary:
    """Незмінний підсумок аналізу комунальних показників (варіант 9)."""

    total_count: int
    selected_count: int
    threshold: float
    all_meters: frozenset[str]
    meters: frozenset[str]
    meter_totals: tuple[tuple[str, float], ...]
    meter_costs: tuple[tuple[str, float], ...]
    consumption_cost: float
    max_reading: BillableReading | None

    def meter_totals_map(self) -> dict[str, float]:
        """Повертає словник сумарного споживання за лічильниками."""
        return dict(self.meter_totals)

    def meter_costs_map(self) -> dict[str, float]:
        """Повертає словник витрат (cost()) за лічильниками."""
        return dict(self.meter_costs)
