"""Форматування детермінованого текстового звіту та безпечний запис у UTF-8."""

from pathlib import Path
from types import TracebackType
from typing import TextIO

from .models import ReportSummary


class ReportWriter:
    """Контекстний менеджер для безпечного запису текстового звіту у UTF-8."""

    def __init__(self, path: Path) -> None:
        """Ініціалізує шлях призначення без відкриття файлу до входу в with."""
        self.path = path
        self._handle: TextIO | None = None
        self._closed: bool = True

    @property
    def closed(self) -> bool:
        """Повертає True, якщо файл закритий або ще не відкривався."""
        return self._closed

    def __enter__(self) -> "ReportWriter":
        """Створює батьківський каталог і відкриває файл на запис у UTF-8."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._handle = self.path.open("w", encoding="utf-8", newline="\n")
        self._closed = False
        return self

    def write(self, text: str) -> int:
        """Записує текст у відкритий файл звіту."""
        if self._handle is None or self._closed:
            raise RuntimeError("Спроба запису у закритий ReportWriter")
        return self._handle.write(text)

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> bool:
        """Гарантовано закриває файл навіть за винятку та не пригнічує помилки."""
        if self._handle is not None:
            try:
                self._handle.close()
            finally:
                self._closed = True
                self._handle = None
        return False


def format_report(summary: ReportSummary) -> str:
    """Форматує незмінний підсумок ReportSummary у детермінований текст (сумісний із ЛР6)."""
    all_meters = sorted(summary.all_meters)
    selected_meters = sorted(summary.meters)
    top_record = summary.max_reading

    lines = [
        "Звіт: комунальні показники (варіант 9)",
        f"Усього записів: {summary.total_count}",
        f"Поріг відбору (value > threshold): {summary.threshold:.2f}",
        f"Відібрано записів: {summary.selected_count}",
        f"Унікальні лічильники (усі): {'; '.join(all_meters) if all_meters else 'немає'}",
        (
            "Унікальні лічильники (відібрані): "
            f"{'; '.join(selected_meters) if selected_meters else 'немає'}"
        ),
        f"Вартість споживання: {summary.consumption_cost:.2f} грн",
    ]

    if top_record is None:
        lines.append("Найбільший показник: немає")
    else:
        lines.append(
            f"Найбільший показник: {top_record.value:.2f} ({top_record.meter}, {top_record.date})"
        )

    lines.append("Сума споживання за лічильниками:")
    if not summary.meter_totals:
        lines.append("  немає даних")
    else:
        for meter, amount in sorted(summary.meter_totals):
            lines.append(f"  {meter}: {amount:.2f}")

    return "\n".join(lines) + "\n"


def write_report(path: Path, text: str) -> None:
    """Записує текстовий звіт у UTF-8 через контекстний менеджер ReportWriter."""
    with ReportWriter(path) as writer:
        writer.write(text)
