# Python-блок курсу КЗП: Комунальні показники (варіант 9)

Окрема основна гілка **`python-main`** для Python-лабораторних робіт №6 та №7 (варіант 9 — «Комунальні показники»).

## Лабораторна робота №6: обробка даних засобами Python

У лабораторній роботі №6 створено модульний Python-пакет `kzp_lab06` (`kzp-data-report`, версія `6.0.0`) для варіанта 9 («Комунальні показники»). Програма читає UTF-8 CSV через `csv.DictReader`, перетворює поля на типізовані значення, виконує відбір, агрегування та формує детермінований текстовий звіт без зміни вхідного файлу.

### Структура модулів (`src/kzp_lab06/`)

- `__init__.py` — публічний API та версія пакета (`6.0.0`);
- `errors.py` — власний виняток `DataError(ValueError)`;
- `loader.py` — читання UTF-8 CSV (`newline=""`), перевірка заголовка `meter,date,value,tariff`, нормалізація полів і валідація з номером рядка та `raise ... from`;
- `analysis.py` — відбір `value > threshold` (типово `threshold = 20.0`), множина унікальних лічильників, словник сум за лічильниками, вартість споживання, найбільший показник та функція `make_summary(records, *metrics, threshold=20.0, **labels)`;
- `reporting.py` — детерміноване форматування (`format_report`) і запис UTF-8 файлу через `with` та `Path.open` (`write_report`);
- `cli.py` — інтерфейс командного рядка `kzp-lab06` / `python -m kzp_lab06.cli` (код `0` при успіху, код `2` і повідомлення UTF-8 у `stderr` при `DataError`).

### Формат вхідного CSV (`data/utility_readings.csv`)

Кодування UTF-8, роздільник `,`, обов'язковий заголовок `meter,date,value,tariff` (дата ISO `YYYY-MM-DD`, `value` та `tariff` — скінченні невід'ємні числа). Підтримуються поля з комою в лапках (наприклад, `"Електроенергія, день"`). Для перевірки помилкового сценарію CLI додано `data/broken_readings.csv`.

## Лабораторна робота №7: об'єктно-орієнтована обробка даних у Python

У лабораторній роботі №7 словникові записи лабораторної роботи №6 перетворено на об'єктну модель у пакеті `kzp_lab07` (`kzp-data-report`, версія `7.0.0`, варіант 9 — «Комунальні показники») зі збереженням формату CSV (`data/utility_readings.csv`), посимвольної еквівалентності зовнішнього звіту та зворотної сумісності з `kzp_lab06`.

### Структура модулів (`src/kzp_lab07/`)

- `__init__.py` — публічний API та версія пакета (`7.0.0`);
- `errors.py` — власний виняток `DataError(ValueError)`;
- `models.py` — протокол `BillableReading(Protocol)` із властивостями й методом `cost()`, базовий клас `Reading` із `@property`/setter-валідацією та спеціальними методами (`__str__`, `__repr__`, `__eq__`, `__lt__`), підтипи `ElectricityReading` (`cost()` із коефіцієнтом тарифної зони `zone_factor`) і `WaterReading` (`cost()` із платою за водовідведення `drainage_fee`), а також незмінний `@dataclass(frozen=True)` `ReportSummary`;
- `loader.py` — читання UTF-8 CSV через `csv.DictReader` і фабрика `build_reading()` на межі завантаження, що створює підтипи й обгортає помилки з номером рядка та `raise ... from`;
- `analysis.py` — поліморфні функції аналізу (`select_above_threshold`, `unique_meters`, `meter_totals`, `meter_costs`, `total_consumption_cost`, `max_reading`, `highest_cost_reading`, `make_summary`), які працюють виключно через протокол `BillableReading` / duck typing без `isinstance` для конкретних підтипів;
- `reporting.py` — власний контекстний менеджер `ReportWriter` для безпечного запису UTF-8, `format_report(ReportSummary)` (посимвольно еквівалентний ЛР6) і `write_report`;
- `cli.py` — інтерфейс командного рядка `kzp-lab07` / `python -m kzp_lab07.cli` (код `0` при успіху, код `2` і повідомлення UTF-8 у `stderr` при `DataError`).

### Налаштування, перевірка й запуск

```powershell
# Створення віртуального середовища і встановлення залежностей (Windows PowerShell)
python -m venv .venv
.venv\Scripts\python.exe -m pip install -e ".[dev]"

# Тести (27 ЛР6 + 20 ЛР7 = 47), лінтер і перевірка форматування
.venv\Scripts\python.exe -m pytest -v
.venv\Scripts\ruff.exe check .
.venv\Scripts\ruff.exe format --check .

# Збірка wheel та перевірка встановлення у чисте середовище без dev-залежностей
.venv\Scripts\python.exe -m build --wheel
python -m venv .venv-wheel
.venv-wheel\Scripts\python.exe -m pip install --no-deps dist\kzp_data_report-7.0.0-py3-none-any.whl
.venv-wheel\Scripts\kzp-lab07.exe --version
.venv-wheel\Scripts\python.exe -m kzp_lab07.cli data\utility_readings.csv reports\wheel-summary-lab07.txt
```

У macOS та Ubuntu замість `.venv\Scripts\python.exe` використовується `.venv/bin/python`. Workflow GitHub Actions (`Python CI`) запускає `pytest`, `ruff check`, `ruff format --check`, збірку wheel (`python -m build --wheel`), перевірку CLI (успішний, еквівалентність із ЛР6 та помилковий сценарій із кодом `2`) в окремому `.venv-wheel` і публікацію `dist/*.whl` на `ubuntu-latest`, `windows-latest` і `macos-latest`. Детальний звіт наведений у [REPORT.md](REPORT.md).
