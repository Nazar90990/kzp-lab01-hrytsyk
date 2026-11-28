package ua.lpnu.kzp;

import java.util.DoubleSummaryStatistics;
import java.util.List;
import java.util.Objects;

/** Обчислює показники для різнорідного набору перевірених показників через Stream API. */
public final class UtilityReportCalculator {

    private UtilityReportCalculator() {
    }

    /**
     * Обчислює сумарне споживання, загальну вартість і максимальне споживання
     * за допомогою потокових запитів без ручного циклу.
     *
     * @param records перевірені показники будь-яких реалізацій базового типу
     * @return агреговані показники
     * @throws NullPointerException якщо {@code records} дорівнює {@code null}
     */
    public static Summary calculate(List<? extends UtilityReading> records) {
        Objects.requireNonNull(records, "Список показників не може бути null");
        DoubleSummaryStatistics consumptionStats = UtilityStreamQueries.consumptionStatistics(records);
        double totalCost = records.stream()
                .mapToDouble(UtilityReading::consumptionCost)
                .sum();
        double maximumConsumption = consumptionStats.getCount() == 0 ? 0.0 : consumptionStats.getMax();
        return new Summary(
                Math.toIntExact(consumptionStats.getCount()),
                consumptionStats.getSum(),
                totalCost,
                maximumConsumption);
    }

    /** Результат обчислення показників. */
    public record Summary(int validCount, double totalConsumption, double totalCost,
                          double maximumConsumption) {
    }
}