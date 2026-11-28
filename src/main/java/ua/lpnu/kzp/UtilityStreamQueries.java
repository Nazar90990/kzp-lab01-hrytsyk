package ua.lpnu.kzp;

import java.util.Comparator;
import java.util.DoubleSummaryStatistics;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Optional;
import java.util.TreeMap;
import java.util.stream.Collectors;
import java.util.stream.Stream;

/**
 * Набір чистих потокових запитів Stream API для поліморфної колекції комунальних показників (варіант 9).
 *
 * <p>Жоден метод не змінює вхідну колекцію та не містить розгалужень за конкретними підтипами.</p>
 */
public final class UtilityStreamQueries {

    /** Стандартний поріг споживання для фільтрації показників варіанта 9. */
    public static final double DEFAULT_CONSUMPTION_THRESHOLD = 40.0;

    /** Стандартний розмір вибірки top-N. */
    public static final int DEFAULT_TOP_LIMIT = 5;

    /**
     * Складений компаратор для top-N: споживання за спаданням,
     * а за рівності значення — дата у форматі {@code YYYY-MM-DD} за зростанням.
     */
    public static final Comparator<UtilityReading> BY_VALUE_DESC_THEN_DATE =
            Comparator.comparingDouble(UtilityReading::value)
                    .reversed()
                    .thenComparing(UtilityReading::date);

    private UtilityStreamQueries() {
    }

    /**
     * Відбирає показники, обсяг споживання яких строго перевищує заданий поріг.
     *
     * @param readings вхідна колекція показників
     * @param threshold порогове значення споживання (скінченне невід'ємне число)
     * @return новий незмінний список показників зі значенням {@code value > threshold}
     * @throws NullPointerException якщо {@code readings} дорівнює {@code null}
     * @throws IllegalArgumentException якщо {@code threshold} не є скінченним невід'ємним числом
     */
    public static List<UtilityReading> readingsAboveThreshold(
            List<? extends UtilityReading> readings, double threshold) {
        if (!Double.isFinite(threshold) || threshold < 0.0) {
            throw new IllegalArgumentException("Поріг має бути невід'ємним скінченним числом");
        }
        return streamOf(readings)
                .filter(reading -> reading.value() > threshold)
                .toList();
    }

    /**
     * Перетворює показники на список числових обсягів споживання.
     *
     * @param readings вхідна колекція показників
     * @return новий незмінний список значень споживання у порядку надходження
     * @throws NullPointerException якщо {@code readings} дорівнює {@code null}
     */
    public static List<Double> consumptionValues(List<? extends UtilityReading> readings) {
        return streamOf(readings)
                .map(UtilityReading::value)
                .toList();
    }

    /**
     * Повертає відсортований список унікальних назв лічильників.
     *
     * @param readings вхідна колекція показників
     * @return новий незмінний список унікальних назв лічильників в алфавітному порядку
     * @throws NullPointerException якщо {@code readings} дорівнює {@code null}
     */
    public static List<String> distinctMeters(List<? extends UtilityReading> readings) {
        return streamOf(readings)
                .map(UtilityReading::meter)
                .distinct()
                .sorted()
                .toList();
    }

    /**
     * Групує показники за назвою лічильника та обчислює сумарне споживання для кожного лічильника.
     *
     * <p>Використовує {@link TreeMap} для стабільного впорядкування ключів.</p>
     *
     * @param readings вхідна колекція показників
     * @return карта {@code лічильник -> сума споживання}
     * @throws NullPointerException якщо {@code readings} дорівнює {@code null}
     */
    public static Map<String, Double> totalConsumptionByMeter(List<? extends UtilityReading> readings) {
        return streamOf(readings)
                .collect(Collectors.groupingBy(
                        UtilityReading::meter,
                        TreeMap::new,
                        Collectors.summingDouble(UtilityReading::value)));
    }

    /**
     * Виконує дворівневе групування: спочатку за категорією {@link UtilityKind},
     * а всередині категорії — за назвою лічильника із сумою споживання.
     *
     * @param readings вхідна колекція показників
     * @return вкладена карта {@code категорія -> (лічильник -> сума споживання)}
     * @throws NullPointerException якщо {@code readings} дорівнює {@code null}
     */
    public static Map<UtilityKind, Map<String, Double>> totalConsumptionByKindAndMeter(
            List<? extends UtilityReading> readings) {
        return streamOf(readings)
                .collect(Collectors.groupingBy(
                        UtilityReading::kind,
                        () -> new EnumMap<>(UtilityKind.class),
                        Collectors.groupingBy(
                                UtilityReading::meter,
                                TreeMap::new,
                                Collectors.summingDouble(UtilityReading::value))));
    }

    /**
     * Обчислює зведену статистику (кількість, суму, мінімум, максимум, середнє) за обсягом споживання.
     *
     * <p>Для порожньої колекції {@code count == 0}, {@code sum == 0.0},
     * {@code min == Double.POSITIVE_INFINITY}, {@code max == Double.NEGATIVE_INFINITY},
     * {@code average == 0.0}.</p>
     *
     * @param readings вхідна колекція показників
     * @return об'єкт статистики {@link DoubleSummaryStatistics}
     * @throws NullPointerException якщо {@code readings} дорівнює {@code null}
     */
    public static DoubleSummaryStatistics consumptionStatistics(List<? extends UtilityReading> readings) {
        return streamOf(readings)
                .collect(Collectors.summarizingDouble(UtilityReading::value));
    }

    /**
     * Повертає перші {@code limit} показників, відсортованих за споживанням за спаданням,
     * а за рівного споживання — за датою за зростанням.
     *
     * @param readings вхідна колекція показників
     * @param limit максимальна кількість елементів результату (невід'ємне число)
     * @return новий незмінний список із не більше ніж {@code limit} елементів
     * @throws NullPointerException якщо {@code readings} дорівнює {@code null}
     * @throws IllegalArgumentException якщо {@code limit < 0}
     */
    public static List<UtilityReading> topReadingsByConsumption(
            List<? extends UtilityReading> readings, int limit) {
        if (limit < 0) {
            throw new IllegalArgumentException("Ліміт не може бути від'ємним");
        }
        return streamOf(readings)
                .sorted(BY_VALUE_DESC_THEN_DATE)
                .limit(limit)
                .toList();
    }

    /**
     * Шукає перший показник із вказаною назвою лічильника в початковому порядку колекції.
     *
     * @param readings вхідна колекція показників
     * @param meter назва лічильника для пошуку
     * @return {@link Optional} із першим знайденим показником або {@link Optional#empty()}, якщо не знайдено
     * @throws NullPointerException якщо {@code readings} або {@code meter} дорівнює {@code null}
     */
    public static Optional<UtilityReading> findFirstByMeter(
            List<? extends UtilityReading> readings, String meter) {
        Objects.requireNonNull(meter, "Назва лічильника не може бути null");
        return streamOf(readings)
                .filter(reading -> reading.meter().equals(meter))
                .findFirst();
    }

    private static Stream<UtilityReading> streamOf(List<? extends UtilityReading> readings) {
        return Objects.requireNonNull(readings, "Список показників не може бути null")
                .stream()
                .map(UtilityReading.class::cast);
    }
}
