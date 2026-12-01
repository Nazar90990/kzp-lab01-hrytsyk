package ua.lpnu.kzp;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.LocalDate;
import java.time.format.DateTimeParseException;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Objects;

/**
 * Плоский незмінний запис комунального показника варіанта 9 для CSV-експорту та імпорту.
 *
 * <p>Порядок стовпців при експорті визначається алфавітним порядком Java-імен полів:
 * {@code date} («дата»), {@code meter} («лічильник»), {@code tariff} («тариф»),
 * {@code value} («значення»).</p>
 */
public final class UtilityReadingRecord {

    @CsvColumn("лічильник")
    private final String meter;

    @CsvColumn("дата")
    private final LocalDate date;

    @CsvColumn("значення")
    private final double value;

    @CsvColumn("тариф")
    private final double tariff;

    /**
     * Створює перевірений запис комунального показника.
     *
     * @param meter назва або ідентифікатор лічильника (непорожній рядок)
     * @param date календарна дата зняття показника
     * @param value обсяг споживання (скінченне невід'ємне число)
     * @param tariff тариф за одиницю споживання (скінченне невід'ємне число)
     * @throws IllegalArgumentException якщо порушено інваріанти будь-якого поля
     */
    public UtilityReadingRecord(String meter, LocalDate date, double value, double tariff) {
        if (meter == null || meter.isBlank()) {
            throw new IllegalArgumentException("Назва лічильника не може бути порожньою");
        }
        if (date == null) {
            throw new IllegalArgumentException("Дата показника не може бути null");
        }
        if (!Double.isFinite(value) || value < 0.0) {
            throw new IllegalArgumentException("Споживання має бути скінченним невід'ємним числом");
        }
        if (!Double.isFinite(tariff) || tariff < 0.0) {
            throw new IllegalArgumentException("Тариф має бути скінченним невід'ємним числом");
        }
        this.meter = meter;
        this.date = date;
        this.value = value;
        this.tariff = tariff;
    }

    /**
     * Створює {@code UtilityReadingRecord} на основі доменного показника {@link UtilityReading}.
     *
     * @param reading наявний показник комунальної послуги
     * @return плоский запис для CSV-експорту
     */
    public static UtilityReadingRecord fromUtilityReading(UtilityReading reading) {
        Objects.requireNonNull(reading, "Показник не може бути null");
        return new UtilityReadingRecord(
                reading.meter(),
                LocalDate.parse(reading.date()),
                reading.value(),
                reading.tariff());
    }

    /**
     * Відновлює запис із одного CSV-рядка у детермінованому порядку стовпців
     * ({@code дата,лічильник,тариф,значення}).
     *
     * @param line один CSV-рядок без заголовка
     * @return відновлений перевірений запис
     * @throws DataStorageException якщо формат рядка або значення полів некоректні
     */
    public static UtilityReadingRecord fromCsv(String line) throws DataStorageException {
        List<String> fields = CsvParser.parse(line);
        return fromFields(fields);
    }

    /**
     * Відновлює запис із уже розібраних CSV-полів у порядку
     * {@code [date, meter, tariff, value]}.
     *
     * @param fields список із чотирьох полів CSV
     * @return відновлений перевірений запис
     * @throws DataStorageException якщо кількість полів або їхні типи некоректні
     */
    public static UtilityReadingRecord fromFields(List<String> fields) throws DataStorageException {
        if (fields == null || fields.size() != 4) {
            int count = fields == null ? 0 : fields.size();
            throw new DataStorageException("Очікується 4 поля CSV, отримано: " + count);
        }
        LocalDate parsedDate;
        try {
            parsedDate = LocalDate.parse(fields.get(0));
        } catch (DateTimeParseException exception) {
            throw new DataStorageException(
                    "Некоректна дата у полі 1 (дата): " + fields.get(0), exception);
        }

        double parsedTariff;
        try {
            parsedTariff = Double.parseDouble(fields.get(2));
        } catch (NumberFormatException exception) {
            throw new DataStorageException(
                    "Некоректне число у полі 3 (тариф): " + fields.get(2), exception);
        }

        double parsedValue;
        try {
            parsedValue = Double.parseDouble(fields.get(3));
        } catch (NumberFormatException exception) {
            throw new DataStorageException(
                    "Некоректне число у полі 4 (значення): " + fields.get(3), exception);
        }

        try {
            return new UtilityReadingRecord(fields.get(1), parsedDate, parsedValue, parsedTariff);
        } catch (IllegalArgumentException exception) {
            throw new DataStorageException(
                    "Некоректні значення запису комунального показника: " + exception.getMessage(),
                    exception);
        }
    }

    /**
     * Читає UTF-8 CSV-файл, пропускає рядок заголовка та відновлює всі записи.
     *
     * @param path шлях до CSV-файла
     * @return незмінний список відновлених записів
     * @throws DataStorageException якщо файл неможливо прочитати або його вміст пошкоджений
     */
    public static List<UtilityReadingRecord> readCsv(Path path) throws DataStorageException {
        Objects.requireNonNull(path, "Шлях до CSV не може бути null");
        String csv;
        try {
            csv = Files.readString(path, StandardCharsets.UTF_8);
        } catch (IOException exception) {
            throw new DataStorageException(
                    "Не вдалося прочитати CSV з файла: %s".formatted(path), exception);
        }

        List<List<String>> rows = CsvParser.parseDocument(csv);
        if (rows.size() <= 1) {
            return List.of();
        }
        List<UtilityReadingRecord> restored = new ArrayList<>(rows.size() - 1);
        for (int index = 1; index < rows.size(); index++) {
            restored.add(fromFields(rows.get(index)));
        }
        return List.copyOf(restored);
    }

    /** @return назва або ідентифікатор лічильника */
    public String meter() {
        return meter;
    }

    /** @return дата зняття показника */
    public LocalDate date() {
        return date;
    }

    /** @return обсяг споживання */
    public double value() {
        return value;
    }

    /** @return тариф за одиницю споживання */
    public double tariff() {
        return tariff;
    }

    /**
     * Повертає ключ round-trip варіанта 9 ({@code meter + date}).
     *
     * @return складений ключ запису
     */
    public String roundTripKey() {
        return meter + " | " + date;
    }

    /** Порівнює записи комунальних показників за всіма полями. */
    @Override
    public boolean equals(Object other) {
        if (this == other) {
            return true;
        }
        if (!(other instanceof UtilityReadingRecord record)) {
            return false;
        }
        return Double.compare(value, record.value) == 0
                && Double.compare(tariff, record.tariff) == 0
                && meter.equals(record.meter)
                && date.equals(record.date);
    }

    /** Повертає хеш-код, узгоджений із {@link #equals(Object)}. */
    @Override
    public int hashCode() {
        return Objects.hash(meter, date, value, tariff);
    }

    @Override
    public String toString() {
        return String.format(
                Locale.ROOT,
                "UtilityReadingRecord{meter='%s', date=%s, value=%.2f, tariff=%.2f}",
                meter,
                date,
                value,
                tariff);
    }
}
