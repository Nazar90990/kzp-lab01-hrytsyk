"""Публічний API пакета kzp_lab07 (варіант 9 — об'єктна модель комунальних показників)."""

from .analysis import (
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
from .errors import DataError
from .loader import REQUIRED_FIELDS, build_reading, load_readings
from .models import (
    BillableReading,
    ElectricityReading,
    Reading,
    ReportSummary,
    WaterReading,
)
from .reporting import ReportWriter, format_report, write_report

__version__ = "7.0.0"

__all__ = [
    "DEFAULT_THRESHOLD",
    "REQUIRED_FIELDS",
    "BillableReading",
    "DataError",
    "ElectricityReading",
    "Reading",
    "ReportSummary",
    "ReportWriter",
    "WaterReading",
    "__version__",
    "build_reading",
    "format_report",
    "highest_cost_reading",
    "load_readings",
    "make_summary",
    "max_reading",
    "meter_costs",
    "meter_totals",
    "select_above_threshold",
    "total_consumption_cost",
    "unique_meters",
    "write_report",
]
