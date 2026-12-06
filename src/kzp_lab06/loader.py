"""Читання, валідація та перетворення CSV-файлу комунальних показників."""

import csv
import math
from datetime import date
from pathlib import Path

from .errors import DataError

REQUIRED_FIELDS: frozenset[str] = frozenset({"meter", "date", "value", "tariff"})


def _require_raw_value(row: dict[str | None, str | None], field: str, row_number: int) -> str:
    """Повертає непорожній сирий текст поля або підіймає DataError."""
    raw = row.get(field)
    if raw is None:
        raise DataError(f"Рядок {row_number}: відсутнє значення поля {field}")
    cleaned = raw.strip()
    if not cleaned:
        raise DataError(f"Рядок {row_number}: поле {field} не може бути порожнім")
    return cleaned


def _parse_iso_date(row: dict[str | None, str | None], field: str, row_number: int) -> str:
    """Перевіряє та нормалізує дату у форматі ISO YYYY-MM-DD."""
    raw = _require_raw_value(row, field, row_number)
    if len(raw) != 10:
        raise DataError(f"Рядок {row_number}: поле {field} має бути у форматі YYYY-MM-DD")
    try:
        parsed = date.fromisoformat(raw)
    except ValueError as error:
        raise DataError(f"Рядок {row_number}: поле {field} має некоректну дату '{raw}'") from error
    return parsed.isoformat()


def _parse_non_negative_float(
    row: dict[str | None, str | None], field: str, row_number: int
) -> float:
    """Перетворює текстове поле на невід'ємне скінченне число float."""
    raw = _require_raw_value(row, field, row_number)
    try:
        parsed = float(raw)
    except ValueError as error:
        raise DataError(f"Рядок {row_number}: поле {field} має бути числом") from error
    if not math.isfinite(parsed):
        raise DataError(f"Рядок {row_number}: поле {field} має бути скінченним числом")
    if parsed < 0:
        raise DataError(f"Рядок {row_number}: поле {field} не може бути від'ємним")
    return parsed


def load_records(path: Path) -> list[dict[str, object]]:
    """Читає UTF-8 CSV-файл, перевіряє заголовок і перетворює рядки на типізовані записи.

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
            records: list[dict[str, object]] = []
            for row_number, row in enumerate(reader, start=2):
                if None in row:
                    raise DataError(f"Рядок {row_number}: виявлено зайві стовпці у CSV")
                meter = _require_raw_value(row, "meter", row_number)
                reading_date = _parse_iso_date(row, "date", row_number)
                value = _parse_non_negative_float(row, "value", row_number)
                tariff = _parse_non_negative_float(row, "tariff", row_number)
                records.append(
                    {
                        "meter": meter,
                        "date": reading_date,
                        "value": value,
                        "tariff": tariff,
                    }
                )
            return records
    except (OSError, UnicodeDecodeError, csv.Error) as error:
        raise DataError(f"Не вдалося прочитати CSV-файл '{path}': {error}") from error
