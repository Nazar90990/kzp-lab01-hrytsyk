"""Читання CSV-файлу комунальних показників і побудова об'єктів предметної моделі."""

import csv
from pathlib import Path

from .errors import DataError
from .models import ElectricityReading, Reading, WaterReading

REQUIRED_FIELDS: frozenset[str] = frozenset({"meter", "date", "value", "tariff"})


def _require_raw_value(row: dict[str | None, str | None], field: str, row_number: int) -> str:
    """Повертає непорожній сирий текст поля або підіймає DataError із номером рядка."""
    raw = row.get(field)
    if raw is None:
        raise DataError(f"Рядок {row_number}: відсутнє значення поля {field}")
    cleaned = raw.strip()
    if not cleaned:
        raise DataError(f"Рядок {row_number}: поле {field} не може бути порожнім")
    return cleaned


def _parse_float_field(row: dict[str | None, str | None], field: str, row_number: int) -> float:
    """Перетворює текстове поле CSV на float зі збереженням першопричини помилки."""
    raw = _require_raw_value(row, field, row_number)
    try:
        return float(raw)
    except ValueError as error:
        raise DataError(f"Рядок {row_number}: поле {field} має бути числом") from error


def build_reading(row: dict[str | None, str | None], row_number: int) -> Reading:
    """Фабрика на межі завантаження: перетворює CSV-рядок на відповідний підтип Reading.

    Вибір підтипу виконується лише тут за назвою лічильника, а перевірка доменних
    інваріантів делегується конструкторам і сеттерам моделі.
    """
    if None in row:
        raise DataError(f"Рядок {row_number}: виявлено зайві стовпці у CSV")

    meter = _require_raw_value(row, "meter", row_number)
    reading_date = _require_raw_value(row, "date", row_number)
    value = _parse_float_field(row, "value", row_number)
    tariff = _parse_float_field(row, "tariff", row_number)

    lowered = meter.casefold()
    try:
        if lowered.startswith("електро") or lowered.startswith("electric"):
            zone_factor = 0.5 if ("ніч" in lowered or "night" in lowered) else 1.0
            return ElectricityReading(
                meter=meter,
                date=reading_date,
                value=value,
                tariff=tariff,
                zone_factor=zone_factor,
            )
        if lowered.startswith("вод") or lowered.startswith("water"):
            return WaterReading(
                meter=meter,
                date=reading_date,
                value=value,
                tariff=tariff,
            )
        return Reading(
            meter=meter,
            date=reading_date,
            value=value,
            tariff=tariff,
        )
    except ValueError as error:
        raise DataError(f"Рядок {row_number}: {error}") from error


def load_readings(path: Path) -> list[Reading]:
    """Читає UTF-8 CSV-файл, перевіряє заголовок і повертає список об'єктів Reading.

    Порожній файл без заголовка відхиляється як DataError.
    Файл із коректним заголовком без рядків даних повертає порожній список.
    """
    try:
        with path.open("r", encoding="utf-8", newline="") as source:
            reader = csv.DictReader(source)
            fieldnames = reader.fieldnames
            if fieldnames is None:
                raise DataError("Некоректний заголовок CSV: файл порожній або відсутній заголовок")
            normalized_header = [name.strip() for name in fieldnames]
            if len(normalized_header) != len(REQUIRED_FIELDS) or (
                set(normalized_header) != REQUIRED_FIELDS
            ):
                missing = sorted(REQUIRED_FIELDS - set(normalized_header))
                extra = sorted(set(normalized_header) - REQUIRED_FIELDS)
                details: list[str] = []
                if missing:
                    details.append(f"відсутні стовпці: {', '.join(missing)}")
                if extra:
                    details.append(f"зайві стовпці: {', '.join(extra)}")
                if not details:
                    details.append("дублікати в заголовку")
                raise DataError(f"Некоректний заголовок CSV ({'; '.join(details)})")

            reader.fieldnames = normalized_header
            return [
                build_reading(row, row_number) for row_number, row in enumerate(reader, start=2)
            ]
    except (OSError, UnicodeDecodeError, csv.Error) as error:
        raise DataError(f"Не вдалося прочитати CSV-файл '{path}': {error}") from error
