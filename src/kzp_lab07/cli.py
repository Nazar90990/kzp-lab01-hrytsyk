"""Інтерфейс командного рядка для об'єктної обробки CSV-файлу комунальних показників."""

import argparse
from pathlib import Path
import sys

from . import __version__
from .analysis import DEFAULT_THRESHOLD, make_summary
from .errors import DataError
from .loader import load_readings
from .reporting import format_report, write_report


def _print_data_error(error: DataError) -> None:
    """Виводить повідомлення про помилку даних у stderr із кодуванням UTF-8."""
    try:
        sys.stderr.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    print(f"Помилка даних: {error}", file=sys.stderr)


def build_parser() -> argparse.ArgumentParser:
    """Створює парсер аргументів командного рядка для kzp-lab07."""
    parser = argparse.ArgumentParser(
        prog="kzp-lab07",
        description=(
            "Об'єктно-орієнтований аналіз CSV-файлу комунальних показників "
            "(варіант 9) і запис текстового звіту."
        ),
    )
    parser.add_argument(
        "input_csv",
        type=Path,
        help="Шлях до вхідного UTF-8 CSV-файлу (meter,date,value,tariff).",
    )
    parser.add_argument(
        "output_report",
        type=Path,
        help="Шлях до вихідного текстового звіту (UTF-8).",
    )
    parser.add_argument(
        "--threshold",
        type=float,
        default=DEFAULT_THRESHOLD,
        help=f"Поріг відбору за полем value (value > threshold), типово {DEFAULT_THRESHOLD:.1f}.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"kzp-lab07 {__version__}",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Точка входу CLI: читає CSV у об'єкти Reading, виконує аналіз і записує звіт."""
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        readings = load_readings(args.input_csv)
        summary = make_summary(readings, threshold=args.threshold)
        write_report(args.output_report, format_report(summary))
    except DataError as error:
        _print_data_error(error)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
