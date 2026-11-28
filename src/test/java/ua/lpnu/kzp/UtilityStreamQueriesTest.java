package ua.lpnu.kzp;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.ArrayList;
import java.util.DoubleSummaryStatistics;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.TreeMap;

import org.junit.jupiter.api.Test;

class UtilityStreamQueriesTest {

    private final List<UtilityReading> readings = List.of(
            new ElectricityReading("Електроенергія", "2026-09-01", 145.5, 4.32),
            new WaterReading("Вода", "2026-09-02", 12.3, 30.50),
            new UtilityRecord("Газ", "2026-09-03", 45.0, 7.96),
            new ElectricityReading("Електроенергія", "2026-09-05", 40.0, 4.32),
            new UtilityRecord("Газ", "2026-09-01", 45.0, 7.96),
            new WaterReading("Вода", "2026-09-04", 60.0, 30.50));

    @Test
    void filtersReadingsStrictlyAboveThresholdIncludingBoundaryCheck() {
        List<UtilityReading> above = UtilityStreamQueries.readingsAboveThreshold(
                readings, UtilityStreamQueries.DEFAULT_CONSUMPTION_THRESHOLD);

        assertEquals(4, above.size());
        assertEquals(List.of(145.5, 45.0, 45.0, 60.0), UtilityStreamQueries.consumptionValues(above));
        assertTrue(above.stream().allMatch(reading -> reading.value() > 40.0));
    }

    @Test
    void mapsConsumptionValuesAndExtractsDistinctSortedMeters() {
        assertEquals(List.of(145.5, 12.3, 45.0, 40.0, 45.0, 60.0),
                UtilityStreamQueries.consumptionValues(readings));
        assertEquals(List.of("Вода", "Газ", "Електроенергія"),
                UtilityStreamQueries.distinctMeters(readings));
    }

    @Test
    void groupsTotalConsumptionByMeterAndByKindAndMeter() {
        Map<String, Double> byMeter = UtilityStreamQueries.totalConsumptionByMeter(readings);

        assertEquals(List.of("Вода", "Газ", "Електроенергія"), List.copyOf(byMeter.keySet()));
        assertEquals(72.3, byMeter.get("Вода"), 0.000001);
        assertEquals(90.0, byMeter.get("Газ"), 0.000001);
        assertEquals(185.5, byMeter.get("Електроенергія"), 0.000001);

        Map<UtilityKind, Map<String, Double>> byKindAndMeter =
                UtilityStreamQueries.totalConsumptionByKindAndMeter(readings);
        assertEquals(185.5, byKindAndMeter.get(UtilityKind.ELECTRICITY).get("Електроенергія"), 0.000001);
        assertEquals(72.3, byKindAndMeter.get(UtilityKind.WATER).get("Вода"), 0.000001);
        assertEquals(90.0, byKindAndMeter.get(UtilityKind.OTHER).get("Газ"), 0.000001);
    }

    @Test
    void computesConsumptionSummaryStatistics() {
        DoubleSummaryStatistics stats = UtilityStreamQueries.consumptionStatistics(readings);

        assertEquals(6L, stats.getCount());
        assertEquals(347.8, stats.getSum(), 0.000001);
        assertEquals(12.3, stats.getMin(), 0.000001);
        assertEquals(145.5, stats.getMax(), 0.000001);
        assertEquals(347.8 / 6.0, stats.getAverage(), 0.000001);
    }

    @Test
    void ordersTopNByValueDescendingThenDateAscendingAndHandlesLimitBounds() {
        List<UtilityReading> top5 = UtilityStreamQueries.topReadingsByConsumption(
                readings, UtilityStreamQueries.DEFAULT_TOP_LIMIT);

        assertEquals(5, top5.size());
        assertEquals(List.of(145.5, 60.0, 45.0, 45.0, 40.0), UtilityStreamQueries.consumptionValues(top5));
        assertEquals("2026-09-01", top5.get(2).date());
        assertEquals("2026-09-03", top5.get(3).date());

        assertEquals(List.of(), UtilityStreamQueries.topReadingsByConsumption(readings, 0));
        assertEquals(6, UtilityStreamQueries.topReadingsByConsumption(readings, 10).size());
    }

    @Test
    void findsFirstMatchingMeterForDuplicatesAndReturnsEmptyWhenMissing() {
        Optional<UtilityReading> firstElectricity =
                UtilityStreamQueries.findFirstByMeter(readings, "Електроенергія");
        Optional<UtilityReading> firstWater =
                UtilityStreamQueries.findFirstByMeter(readings, "Вода");
        Optional<UtilityReading> missing =
                UtilityStreamQueries.findFirstByMeter(readings, "Опалення");

        assertTrue(firstElectricity.isPresent());
        assertEquals("2026-09-01", firstElectricity.get().date());
        assertEquals(145.5, firstElectricity.get().value(), 0.000001);

        assertTrue(firstWater.isPresent());
        assertEquals("2026-09-02", firstWater.get().date());
        assertEquals(12.3, firstWater.get().value(), 0.000001);

        assertTrue(missing.isEmpty());
    }

    @Test
    void handlesEmptyInputAcrossAllQueriesAndCalculator() {
        List<UtilityReading> empty = List.of();

        assertTrue(UtilityStreamQueries.readingsAboveThreshold(empty, 40.0).isEmpty());
        assertTrue(UtilityStreamQueries.consumptionValues(empty).isEmpty());
        assertTrue(UtilityStreamQueries.distinctMeters(empty).isEmpty());
        assertTrue(UtilityStreamQueries.totalConsumptionByMeter(empty).isEmpty());
        assertTrue(UtilityStreamQueries.totalConsumptionByKindAndMeter(empty).isEmpty());
        assertTrue(UtilityStreamQueries.topReadingsByConsumption(empty, 5).isEmpty());
        assertTrue(UtilityStreamQueries.findFirstByMeter(empty, "Вода").isEmpty());

        DoubleSummaryStatistics stats = UtilityStreamQueries.consumptionStatistics(empty);
        assertEquals(0L, stats.getCount());
        assertEquals(0.0, stats.getSum(), 0.000001);
        assertEquals(Double.POSITIVE_INFINITY, stats.getMin());
        assertEquals(Double.NEGATIVE_INFINITY, stats.getMax());
        assertEquals(0.0, stats.getAverage(), 0.000001);

        UtilityReportCalculator.Summary summary = UtilityReportCalculator.calculate(empty);
        assertEquals(new UtilityReportCalculator.Summary(0, 0.0, 0.0, 0.0), summary);
    }

    @Test
    void rejectsInvalidThresholdsNegativeLimitsAndNullArguments() {
        assertThrows(IllegalArgumentException.class,
                () -> UtilityStreamQueries.readingsAboveThreshold(readings, -1.0));
        assertThrows(IllegalArgumentException.class,
                () -> UtilityStreamQueries.readingsAboveThreshold(readings, Double.NaN));
        assertThrows(IllegalArgumentException.class,
                () -> UtilityStreamQueries.readingsAboveThreshold(readings, Double.POSITIVE_INFINITY));
        assertThrows(IllegalArgumentException.class,
                () -> UtilityStreamQueries.topReadingsByConsumption(readings, -1));
        assertThrows(NullPointerException.class,
                () -> UtilityStreamQueries.findFirstByMeter(readings, null));
        assertThrows(NullPointerException.class,
                () -> UtilityStreamQueries.consumptionValues(null));
    }

    @Test
    void queriesDoNotMutateMutableInputCollection() {
        List<UtilityReading> mutableInput = new ArrayList<>(readings);
        List<UtilityReading> snapshot = List.copyOf(mutableInput);

        UtilityStreamQueries.readingsAboveThreshold(mutableInput, 40.0);
        UtilityStreamQueries.consumptionValues(mutableInput);
        UtilityStreamQueries.distinctMeters(mutableInput);
        UtilityStreamQueries.totalConsumptionByMeter(mutableInput);
        UtilityStreamQueries.totalConsumptionByKindAndMeter(mutableInput);
        UtilityStreamQueries.consumptionStatistics(mutableInput);
        UtilityStreamQueries.topReadingsByConsumption(mutableInput, 5);
        UtilityStreamQueries.findFirstByMeter(mutableInput, "Газ");
        UtilityReportCalculator.calculate(mutableInput);

        assertEquals(snapshot, mutableInput);
    }

    @Test
    void streamQueriesMatchEquivalentLoopImplementations() {
        List<UtilityReading> loopFiltered = new ArrayList<>();
        List<Double> loopValues = new ArrayList<>();
        Map<String, Double> loopGrouped = new TreeMap<>();
        double loopSum = 0.0;
        double loopTotalCost = 0.0;
        double loopMax = 0.0;
        UtilityReading loopFirstGas = null;

        for (UtilityReading reading : readings) {
            if (reading.value() > UtilityStreamQueries.DEFAULT_CONSUMPTION_THRESHOLD) {
                loopFiltered.add(reading);
            }
            loopValues.add(reading.value());
            loopGrouped.merge(reading.meter(), reading.value(), Double::sum);
            loopSum += reading.value();
            loopTotalCost += reading.consumptionCost();
            loopMax = Math.max(loopMax, reading.value());
            if (loopFirstGas == null && reading.meter().equals("Газ")) {
                loopFirstGas = reading;
            }
        }

        assertEquals(loopFiltered,
                UtilityStreamQueries.readingsAboveThreshold(readings, UtilityStreamQueries.DEFAULT_CONSUMPTION_THRESHOLD));
        assertEquals(loopValues, UtilityStreamQueries.consumptionValues(readings));
        assertEquals(loopGrouped, UtilityStreamQueries.totalConsumptionByMeter(readings));

        DoubleSummaryStatistics streamStats = UtilityStreamQueries.consumptionStatistics(readings);
        assertEquals(readings.size(), streamStats.getCount());
        assertEquals(loopSum, streamStats.getSum(), 0.000001);
        assertEquals(loopMax, streamStats.getMax(), 0.000001);

        UtilityReportCalculator.Summary summary = UtilityReportCalculator.calculate(readings);
        assertEquals(loopSum, summary.totalConsumption(), 0.000001);
        assertEquals(loopTotalCost, summary.totalCost(), 0.000001);
        assertEquals(loopMax, summary.maximumConsumption(), 0.000001);

        assertEquals(Optional.ofNullable(loopFirstGas),
                UtilityStreamQueries.findFirstByMeter(readings, "Газ"));
    }
}
