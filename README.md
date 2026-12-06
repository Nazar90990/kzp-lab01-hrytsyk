# Лабораторна робота №1: Комунальні показники

Консольна Java-програма читає показники комунальних послуг, пропускає хибні записи з поясненням причини, обчислює показники та створює звіт у консолі й файлі. Розширення в лабораторній роботі №2 описано в окремому розділі [«Лабораторна робота №2»](#лабораторна-робота-2-клас-сутність).

## Формат входу

Файл кодується UTF-8. Один запис займає рядок, поля розділені `;`:

```text
meter;date;value;tariff
```

Дата є текстом у форматі `YYYY-MM-DD`. Числа `value` і `tariff` мають бути скінченними та невід'ємними. Приклад `data/input.csv` містить коректні та помилкові рядки:

```text
Електроенергія;2026-09-01;145.5;4.32
Вода;2026-09-02;12.3;30.50
Газ;2026-09-03;помилка;7.96
```

## Показники

Для коректних записів варіанта 9 обчислюються сумарне споживання, загальна вартість (`value * tariff`) і найбільше споживання. Усі числа мають два знаки після крапки та форматуються незалежно від локалі.

## Збірка і запуск

Потрібна Java 25 або новіша. Maven Wrapper завантажує Maven автоматично.

```bash
# Ubuntu/macOS
./mvnw test
./mvnw verify
./mvnw package

# Windows PowerShell
.\mvnw.cmd test
.\mvnw.cmd verify
.\mvnw.cmd package
```

Запуск зі значеннями за замовчуванням:

```bash
java -jar target/lab01.jar
```

Додаткові режими:

```bash
java -jar target/lab01.jar --help
java -jar target/lab01.jar --version
java -jar target/lab01.jar --input path/to/input.csv --output out/custom-report.txt
```

За замовчуванням читається `data/input.csv`, а звіт записується в `out/report.txt`.

### Кодування консолі Windows

Якщо PowerShell неправильно відображає українські символи, перед запуском
можна увімкнути UTF-8:

```powershell
chcp 65001
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
java -jar target\lab01.jar
```

Вхідний файл і звіт програма обробляє у кодуванні UTF-8.

## CI/CD

GitHub Actions запускає `verify` і пакування на `ubuntu-latest`, `windows-latest` та `macos-latest`, використовує кеш Maven і публікує JAR як артефакт з номером workflow-запуску в назві. SpotBugs запускається у фазі `verify`.

Єдине джерело версії програми — `pom.xml`. Під час Maven-збірки значення автоматично підставляється у ресурс програми та показується параметром `--version`. Номер CI-збірки є окремим послідовним номером конкретного запуску workflow: він змінюється для кожного запуску й не описує версію продукту. У CI номер передається до програми через `-Dci.build.number`.

## Лабораторна робота №2: клас-сутність

У лабораторній роботі №2 запис показника замінено незмінним класом-сутністю `UtilityRecord`; формули показників і формат звіту з лабораторної роботи №1 збережено. Повний опис і порівняння поведінки наведено в [REPORT.md](REPORT.md).

### Клас-сутність і валідація

`UtilityRecord` — `final`-клас із `private final`-полями `meter`, `date`, `value` і `tariff`, без сеттерів. Конструктор відхиляє:

- `null`, порожню або пробільну назву лічильника й дату;
- дату не у форматі `YYYY-MM-DD`;
- від'ємні, `NaN` та нескінченні `value` і `tariff` (нуль допустимий).

Статична фабрика `UtilityRecord.fromCsv(String)` перевіряє, що в рядку рівно чотири поля, перетворює числа та створює об'єкт через цей конструктор, тому правила не дублюються. Помилка розбору містить причину; номер рядка додає цикл читання в `ApplicationController`, а некоректний запис не потрапляє до списку й не змінює статистику. `toString` використовує `Locale.ROOT`. Для підсумків використовується незмінний record `UtilityReportCalculator.Summary`.

### Структура програми

Параметри командного рядка розбирає `CommandLineParser`, а `ApplicationController` керує читанням, обробкою записів і створенням звіту. `Main` лише координує запуск і повертає код завершення. Версія визначається у `pom.xml` і автоматично додається Maven до ресурсу збірки, який використовує `--version`.

### Запуск

Команди збірки й запуску ті самі, що наведені вище у розділі «Збірка і запуск». Перевірка якості лабораторної роботи №2: `mvnw.cmd -B clean verify package`, після чого `java -jar target/lab01.jar --version` виводить `2.0.0`.

## Лабораторна робота №3: спадкування та поліморфізм

У цій роботі спільні поля комунального показника винесені до абстрактного `UtilityReading`. Його конкретні типи `ElectricityReading` і `WaterReading` зберігають спільні інваріанти та перевизначають `consumptionCost()`. Для обох типів і сумісного `UtilityRecord` формула лишається `value * tariff`; надбавки за видом послуги не вводилися. `UtilityKind` задає `ELECTRICITY`, `WATER` і `OTHER`.

Фабрика `UtilityReading.fromCsv` створює підтип за відомою назвою послуги. Невідомі назви, зокрема `Газ`, залишаються сумісними через конкретний `UtilityRecord`. Старі API `UtilityRecord` та `UtilityRecordParser.parse` збережені. Контролер зберігає різнорідні записи в `List<UtilityReading>`, а калькулятор викликає поліморфну операцію без розгалуження за підтипами.

`equals` і `hashCode` реалізовані один раз у базовому класі, враховують точний клас і спільні поля; рівність підтипів перевіряється в `HashSet`. Усі попередні тести збережено, додані перевірки обох підтипів, фабрики, невідомого виду, спільної рівності та сумісності контрольного звіту.

Збірка й локальна перевірка:

```powershell
.\mvnw.cmd -B clean verify package
java -jar target\lab01.jar --input data\input.csv --output out\report.txt
java -jar target\lab01.jar --version
```

Проєктна версія — `3.0.0`; стабільне ім'я виконуваного JAR — `lab01.jar`. GitHub Actions налаштований на Ubuntu, Windows і macOS та завантаження JAR-артефакту. Поточний звіт лабораторної №3, включно з локальними результатами й статусом GitHub, наведений у [REPORT.md](REPORT.md).

## Лабораторна робота №4: потокова обробка даних (Stream API)

У лабораторній роботі №4 циклові обчислення замінено чистими декларативними запитами Stream API без зміни зовнішнього формату звіту та попередніх показників варіанта 9.

### Запити Stream API (`UtilityStreamQueries`)

Для поліморфної колекції `List<? extends UtilityReading>` реалізовано незалежні чисті запити (вхідна колекція не мутується, розгалужень за підтипами немає):

- **Фільтрація (`readingsAboveThreshold`)**: `filter(reading -> reading.value() > threshold)` відбирає записи зі споживанням строго понад поріг (стандартний поріг `DEFAULT_CONSUMPTION_THRESHOLD = 40.0`).
- **Перетворення (`consumptionValues`, `distinctMeters`)**: `map(UtilityReading::value)` витягує список споживань; `map(UtilityReading::meter).distinct().sorted()` формує відсортований список унікальних лічильників.
- **Групування (`totalConsumptionByMeter`, `totalConsumptionByKindAndMeter`)**: `Collectors.groupingBy(UtilityReading::meter, TreeMap::new, Collectors.summingDouble(UtilityReading::value))` обчислює суму споживання за кожним лічильником зі стабільним порядком ключів; додатково реалізовано дворівневе групування за `UtilityKind` (`EnumMap`) і лічильником (`TreeMap`).
- **Зведена статистика (`consumptionStatistics`)**: `Collectors.summarizingDouble(UtilityReading::value)` повертає `DoubleSummaryStatistics` (кількість, сума, мінімум, максимум, середнє).
- **Top-N (`topReadingsByConsumption`)**: складений компаратор `BY_VALUE_DESC_THEN_DATE` (`Comparator.comparingDouble(UtilityReading::value).reversed().thenComparing(UtilityReading::date)`) із `.sorted(...).limit(limit)` (для `N = 5`, `N = 0` повертає порожній список, `N < 0` кидає `IllegalArgumentException`).
- **Пошук (`findFirstByMeter`)**: `filter(...).findFirst()` повертає `Optional<UtilityReading>` (перший запис у початковому порядку за дублювання ключа або `Optional.empty()` за відсутності).

`UtilityReportCalculator.calculate(...)` переписано на Stream API (`consumptionStatistics` + `mapToDouble(UtilityReading::consumptionCost).sum()`), а спільну реалізацію `consumptionCost()` винесено в базовий клас `UtilityReading`.

### Збірка й перевірка ЛР4

```powershell
.\mvnw.cmd -B clean verify package
java -jar target\lab01.jar --version
java -jar target\lab01.jar --input data\input.csv --output out\report.txt
```

Проєктна версія — `4.0.0`; стабільне ім'я виконуваного JAR — `lab01.jar`; усі 30 тестів (20 попередніх + 10 нових) і SpotBugs проходять успішно. Детальний звіт і таблиця «цикл → Stream API → результат» наведені у [REPORT.md](REPORT.md).

## Лабораторна робота №5: параметризоване сховище, винятки й CSV-експорт

У лабораторній роботі №5 завершено збереження даних наскрізного Java-застосунку варіанта 9 без зміни попередніх показників і формату контрольного звіту.

### Нові компоненти

- **`Repository<T>`**: типобезпечне сховище без raw types із методами `add(T)` (відхиляє `null`), `all()` (повертає незмінний знімок `List.copyOf`) та `find(Predicate<? super T>)`. `ApplicationController` зберігає зчитані `UtilityReading` у `Repository<UtilityReading>`.
- **`DataStorageException`**: власний checked-виняток із конструкторами `(String)` та `(String, Throwable)` для збереження першопричини (`IOException`, `NumberFormatException`, `DateTimeParseException`, `IllegalArgumentException`, `IllegalAccessException`) без поглинання помилок.
- **`@CsvColumn`**: власна анотація з `@Retention(RetentionPolicy.RUNTIME)` і `@Target(ElementType.FIELD)` для опису заголовків CSV-стовпців.
- **`UtilityReadingRecord`**: плоский незмінний клас запису варіанта 9 (`meter: String`, `date: LocalDate`, `value: double`, `tariff: double`) з інваріантами конструктора, `equals`/`hashCode`, ключем round-trip `meter + date`, фабриками `fromCsv`/`fromFields` та читанням `readCsv(Path)`.
- **`CsvExporter`**: універсальний рефлексивний експортер без прив'язки до конкретного домену. Збирає поля з `@CsvColumn` (включно з успадкованими), детерміновано сортує їх за `Field::getName`, екранує коми, подвійні лапки й перенесення рядків та записує файл через `Path`/`Files` із `StandardCharsets.UTF_8` і `TRUNCATE_EXISTING`.
- **`CsvParser`**: документний парсер на основі машини станів, який коректно розбирає поля в лапках, екрановані `""`, багаторядкові поля та роздільники рядків `LF`, `CRLF`, `CR`.

### Збірка й перевірка ЛР5

```powershell
.\mvnw.cmd -B clean verify package
java -jar target\lab01.jar --version
java -jar target\lab01.jar --input data\input.csv --output out\report.txt --export-csv target\utility-readings.csv
```

Проєктна версія — `5.0.0`; стабільне ім'я виконуваного JAR — `lab01.jar`; усі 43 тести (30 попередніх + 13 нових у `StorageTest`) і SpotBugs проходять успішно. Детальний звіт, повний CSV-приклад, таблиця помилок і результати round-trip наведені у [REPORT.md](REPORT.md).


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

Кодування UTF-8, роздільник `,`, обов'язковий заголовок `meter,date,value,tariff` (дата ISO `YYYY-MM-DD`, `value` та `tariff` — скінченні невід'ємні числа). Підтримуються поля з комою в лапках (наприклад, `"Електроенергія, день"`).

### Налаштування, перевірка й запуск

```powershell
# Створення віртуального середовища і встановлення залежностей (Windows PowerShell)
python -m venv .venv
.venv\Scripts\python.exe -m pip install -e ".[dev]"

# Тести, лінтер і перевірка форматування
.venv\Scripts\python.exe -m pytest -v
.venv\Scripts\ruff.exe check .
.venv\Scripts\ruff.exe format --check .

# Запуск CLI (через модуль або встановлений скрипт)
.venv\Scripts\python.exe -m kzp_lab06.cli data\utility_readings.csv reports\summary.txt
.venv\Scripts\kzp-lab06.exe data\utility_readings.csv reports\summary.txt --threshold 20.0
.venv\Scripts\kzp-lab06.exe --version

# Збірка wheel та перевірка встановлення у чисте середовище без dev-залежностей
.venv\Scripts\python.exe -m build
python -m venv .venv-wheel
.venv-wheel\Scripts\python.exe -m pip install --no-deps dist\kzp_data_report-6.0.0-py3-none-any.whl
.venv-wheel\Scripts\python.exe -m kzp_lab06.cli data\utility_readings.csv reports\wheel-summary.txt
```

У macOS та Ubuntu замість `.venv\Scripts\python.exe` використовується `.venv/bin/python`. Workflow GitHub Actions (`Python CI`) запускає `pytest`, `ruff check`, `ruff format --check`, збірку wheel, перевірку CLI в окремому середовищі та публікацію `dist/*.whl` на `ubuntu-latest`, `windows-latest` і `macos-latest`. Детальний звіт наведений у [REPORT.md](REPORT.md).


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

### Перевірка й запуск ЛР7

```powershell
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

Workflow GitHub Actions (`Python CI`) запускає `pytest`, `ruff check`, `ruff format --check`, збірку wheel (`python -m build --wheel`), перевірку CLI (успішний, еквівалентність із ЛР6 та помилковий сценарій із кодом `2`) в окремому `.venv-wheel` і публікацію `dist/*.whl` на `ubuntu-latest`, `windows-latest` і `macos-latest`. Детальний звіт наведений у [REPORT.md](REPORT.md).
