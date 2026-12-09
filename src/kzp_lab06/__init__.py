"""Публічний API пакета kzp_lab06 (варіант 9 — комунальні показники)."""

from .analysis import (
    DEFAULT_THRESHOLD,
    make_summary,
    max_reading,
    meter_totals,
    select_above_threshold,
    total_consumption_cost,
    unique_meters,
)
from .errors import DataError
from .loader import REQUIRED_FIELDS, load_records
from .reporting import format_report, write_report

__version__ = "6.0.0"

__all__ = [
    "DEFAULT_THRESHOLD",
    "REQUIRED_FIELDS",
    "DataError",
    "__version__",
    "format_report",
    "load_records",
    "make_summary",
    "max_reading",
    "meter_totals",
    "select_above_threshold",
    "total_consumption_cost",
    "unique_meters",
    "write_report",
]
