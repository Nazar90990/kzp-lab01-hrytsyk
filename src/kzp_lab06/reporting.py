"""Форматування детермінованого текстового звіту та запис у файл UTF-8."""

from pathlib import Path


def format_report(summary: dict[str, object]) -> str:
    """Форматує підсумок аналізу комунальних показників у детермінований текст."""
    all_meters = sorted(str(meter) for meter in summary["all_meters"])
    selected_meters = sorted(str(meter) for meter in summary["meters"])
    totals: dict[str, float] = summary["meter_totals"]
    top_record: dict[str, object] | None = summary["max_reading"]

    lines = [
        "Звіт: комунальні показники (варіант 9)",
        f"Усього записів: {summary['total_count']}",
        f"Поріг відбору (value > threshold): {float(summary['threshold']):.2f}",
        f"Відібрано записів: {summary['selected_count']}",
        f"Унікальні лічильники (усі): {'; '.join(all_meters) if all_meters else 'немає'}",
        (
            "Унікальні лічильники (відібрані): "
            f"{'; '.join(selected_meters) if selected_meters else 'немає'}"
        ),
        f"Вартість споживання: {float(summary['consumption_cost']):.2f} грн",
    ]

    if top_record is None:
        lines.append("Найбільший показник: немає")
    else:
        lines.append(
            "Найбільший показник: "
            f"{float(top_record['value']):.2f} "
            f"({top_record['meter']}, {top_record['date']})"
        )

    lines.append("Сума споживання за лічильниками:")
    if not totals:
        lines.append("  немає даних")
    else:
        for meter, amount in sorted(totals.items()):
            lines.append(f"  {meter}: {amount:.2f}")

    return "\n".join(lines) + "\n"


def write_report(path: Path, text: str) -> None:
    """Створює батьківський каталог і записує текстовий звіт у UTF-8 через with."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as target:
        target.write(text)
