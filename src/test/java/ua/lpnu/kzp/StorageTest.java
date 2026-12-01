package ua.lpnu.kzp;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertInstanceOf;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.IOException;
import java.lang.annotation.ElementType;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.annotation.Target;
import java.lang.reflect.Field;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.LocalDate;
import java.time.format.DateTimeParseException;
import java.util.Arrays;
import java.util.List;
import java.util.function.Predicate;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

class StorageTest {

    @TempDir
    Path temporaryDirectory;

    @Test
    void repositoryStoresRecordsReturnsImmutableSnapshotAndSupportsSupertypePredicate() {
        Repository<UtilityReadingRecord> repository = new Repository<>();
        UtilityReadingRecord first = new UtilityReadingRecord(
                "Електроенергія", LocalDate.of(2026, 9, 1), 145.5, 4.32);
        UtilityReadingRecord second = new UtilityReadingRecord(
                "Вода", LocalDate.of(2026, 9, 2), 12.3, 30.50);

        repository.add(first);
        repository.add(second);

        List<UtilityReadingRecord> snapshot = repository.all();
        assertEquals(List.of(first, second), snapshot);
        assertThrows(UnsupportedOperationException.class, () -> snapshot.add(first));

        Predicate<Object> supertypePredicate = item -> item.toString().contains("Вода");
        List<UtilityReadingRecord> found = repository.find(supertypePredicate);
        assertEquals(List.of(second), found);
    }

    @Test
    void repositoryRejectsNullRecordAndNullPredicate() {
        Repository<UtilityReadingRecord> repository = new Repository<>();

        assertThrows(NullPointerException.class, () -> repository.add(null));
        assertThrows(NullPointerException.class, () -> repository.find(null));
    }

    @Test
    void csvColumnAnnotationIsRetainedAtRuntimeAndTargetsFields() throws NoSuchFieldException {
        Retention retention = CsvColumn.class.getAnnotation(Retention.class);
        Target target = CsvColumn.class.getAnnotation(Target.class);

        assertNotNull(retention);
        assertEquals(RetentionPolicy.RUNTIME, retention.value());
        assertNotNull(target);
        assertEquals(List.of(ElementType.FIELD), Arrays.asList(target.value()));

        Field meterField = UtilityReadingRecord.class.getDeclaredField("meter");
        CsvColumn column = meterField.getAnnotation(CsvColumn.class);
        assertNotNull(column);
        assertEquals("лічильник", column.value());
    }

    @Test
    void exportAndRoundTripPreservesFiveRecordsIncludingCommaQuotesAndMultiline() throws Exception {
        Repository<UtilityReadingRecord> repository = new Repository<>();
        repository.add(new UtilityReadingRecord(
                "Електроенергія", LocalDate.of(2026, 9, 1), 145.5, 4.32));
        repository.add(new UtilityReadingRecord(
                "Вода", LocalDate.of(2026, 9, 2), 12.3, 30.50));
        repository.add(new UtilityReadingRecord(
                "Електроенергія, тариф день", LocalDate.of(2026, 9, 3), 88.4, 4.32));
        repository.add(new UtilityReadingRecord(
                "Вода \"Холодна\"", LocalDate.of(2026, 9, 4), 19.7, 30.50));
        repository.add(new UtilityReadingRecord(
                "Газ\nкотельня №1", LocalDate.of(2026, 9, 5), 45.0, 7.96));

        List<UtilityReadingRecord> original = repository.all();
        Path csvPath = temporaryDirectory.resolve("utility-readings.csv");

        CsvExporter.write(csvPath, UtilityReadingRecord.class, original);

        String csvText = Files.readString(csvPath, StandardCharsets.UTF_8);
        List<String> physicalLines = Files.readAllLines(csvPath, StandardCharsets.UTF_8);
        List<List<String>> logicalRows = CsvParser.parseDocument(csvText);
        List<UtilityReadingRecord> restored = UtilityReadingRecord.readCsv(csvPath);

        assertEquals("дата,лічильник,тариф,значення", String.join(",", logicalRows.get(0)));
        assertTrue(csvText.contains("\"Електроенергія, тариф день\""));
        assertTrue(csvText.contains("\"Вода \"\"Холодна\"\"\""));
        assertTrue(csvText.contains("\"Газ\nкотельня №1\""));
        assertEquals(7, physicalLines.size());
        assertEquals(6, logicalRows.size());
        assertEquals(5, restored.size());
        assertEquals(original, restored);
        assertEquals(
                original.stream().map(UtilityReadingRecord::roundTripKey).toList(),
                restored.stream().map(UtilityReadingRecord::roundTripKey).toList());
    }

    @Test
    void exporterWorksWithArbitraryDomainIndependentClassAndInheritedFields() throws Exception {
        List<CustomSensorRow> sensors = List.of(
                new CustomSensorRow("S-01", SensorStatus.ACTIVE, "Датчик, корпус \"Б\"", 42, "ignored"));
        Path csvPath = temporaryDirectory.resolve("sensors.csv");

        CsvExporter.write(csvPath, CustomSensorRow.class, sensors);

        String csvText = Files.readString(csvPath, StandardCharsets.UTF_8);
        List<List<String>> rows = CsvParser.parseDocument(csvText);

        assertEquals(2, rows.size());
        assertEquals(List.of("Код", "Цикли", "Опис", "Стан"), rows.get(0));
        assertEquals(List.of("S-01", "42", "Датчик, корпус \"Б\"", "ACTIVE"), rows.get(1));
    }

    @Test
    void handlesEmptyDatasetAndEmptyCsvDocument() throws Exception {
        Path emptyPath = temporaryDirectory.resolve("empty.csv");

        CsvExporter.write(emptyPath, UtilityReadingRecord.class, List.of());

        String csvText = Files.readString(emptyPath, StandardCharsets.UTF_8);
        assertEquals(List.of(List.of("дата", "лічильник", "тариф", "значення")),
                CsvParser.parseDocument(csvText));
        assertEquals(List.of(), UtilityReadingRecord.readCsv(emptyPath));
        assertEquals(List.of(), CsvParser.parseDocument(""));
    }

    @Test
    void rejectsInvalidModelValuesInConstructor() {
        LocalDate date = LocalDate.of(2026, 9, 1);

        assertThrows(IllegalArgumentException.class,
                () -> new UtilityReadingRecord(null, date, 10.0, 2.0));
        assertThrows(IllegalArgumentException.class,
                () -> new UtilityReadingRecord("   ", date, 10.0, 2.0));
        assertThrows(IllegalArgumentException.class,
                () -> new UtilityReadingRecord("Вода", null, 10.0, 2.0));
        assertThrows(IllegalArgumentException.class,
                () -> new UtilityReadingRecord("Вода", date, -1.0, 2.0));
        assertThrows(IllegalArgumentException.class,
                () -> new UtilityReadingRecord("Вода", date, Double.NaN, 2.0));
        assertThrows(IllegalArgumentException.class,
                () -> new UtilityReadingRecord("Вода", date, 10.0, Double.POSITIVE_INFINITY));
    }

    @Test
    void rejectsMalformedCsvFormatAndQuotes() {
        assertThrows(DataStorageException.class,
                () -> UtilityReadingRecord.fromCsv("2026-09-01,Вода,30.50"));
        assertThrows(DataStorageException.class,
                () -> UtilityReadingRecord.fromCsv("2026-09-01,Вода,30.50,12.3,зайве"));
        assertThrows(DataStorageException.class,
                () -> CsvParser.parseDocument("2026-09-01,\"Незакриті лапки,30.50,12.3"));
        assertThrows(DataStorageException.class,
                () -> CsvParser.parseDocument("2026-09-01,\"Закриті\"помилка,30.50,12.3"));
        assertThrows(DataStorageException.class,
                () -> CsvParser.parseDocument(null));
    }

    @Test
    void wrapsValueDateAndEnumParsingErrorsWithCause() {
        DataStorageException badNumber = assertThrows(DataStorageException.class,
                () -> UtilityReadingRecord.fromCsv("2026-09-01,Газ,7.96,помилка"));
        assertInstanceOf(NumberFormatException.class, badNumber.getCause());

        DataStorageException badDate = assertThrows(DataStorageException.class,
                () -> UtilityReadingRecord.fromCsv("2026-99-99,Газ,7.96,45.0"));
        assertInstanceOf(DateTimeParseException.class, badDate.getCause());

        DataStorageException negativeValue = assertThrows(DataStorageException.class,
                () -> UtilityReadingRecord.fromCsv("2026-09-01,Газ,7.96,-5.0"));
        assertInstanceOf(IllegalArgumentException.class, negativeValue.getCause());

        DataStorageException badEnum = assertThrows(DataStorageException.class,
                () -> CustomSensorRow.parseStatus("UNKNOWN_STATE"));
        assertInstanceOf(IllegalArgumentException.class, badEnum.getCause());
    }

    @Test
    void wrapsFileErrorsWithIoExceptionCause() throws Exception {
        Path directory = temporaryDirectory.resolve("directory-not-a-file");
        Files.createDirectory(directory);

        DataStorageException writeError = assertThrows(DataStorageException.class,
                () -> CsvExporter.write(directory, UtilityReadingRecord.class, List.of()));
        assertInstanceOf(IOException.class, writeError.getCause());

        Path missingFile = temporaryDirectory.resolve("missing.csv");
        DataStorageException readError = assertThrows(DataStorageException.class,
                () -> UtilityReadingRecord.readCsv(missingFile));
        assertInstanceOf(IOException.class, readError.getCause());
    }

    @Test
    void rejectsClassWithoutCsvColumnsAndNullRecordInExport() {
        Path csvPath = temporaryDirectory.resolve("invalid.csv");

        assertThrows(DataStorageException.class,
                () -> CsvExporter.write(csvPath, PlainObjectWithoutAnnotations.class, List.of()));

        List<UtilityReadingRecord> listWithNull = Arrays.asList(
                new UtilityReadingRecord("Вода", LocalDate.of(2026, 9, 2), 12.3, 30.50),
                null);
        assertThrows(DataStorageException.class,
                () -> CsvExporter.write(csvPath, UtilityReadingRecord.class, listWithNull));
    }

    @Test
    void parsesLfCrlfAndCrLineEndingsWithUtf8Encoding() throws Exception {
        UtilityReadingRecord expected = new UtilityReadingRecord(
                "Електроенергія, Львів", LocalDate.of(2026, 9, 1), 145.5, 4.32);

        for (String separator : List.of("\n", "\r\n", "\r")) {
            String content = "дата,лічильник,тариф,значення" + separator
                    + "2026-09-01,\"Електроенергія, Львів\",4.32,145.5" + separator;
            Path path = temporaryDirectory.resolve("line-ending-" + separator.length() + ".csv");
            Files.writeString(path, content, StandardCharsets.UTF_8);

            List<UtilityReadingRecord> restored = UtilityReadingRecord.readCsv(path);
            assertEquals(List.of(expected), restored);
        }
    }

    @Test
    void commandLineExportCsvCreatesValidUtf8FileAndPreservesControlReport() throws Exception {
        Path outputReport = temporaryDirectory.resolve("report.txt");
        Path exportedCsv = temporaryDirectory.resolve("exported.csv");

        int exitCode = Main.run(new String[]{
                "--input", Path.of("data", "input.csv").toString(),
                "--output", outputReport.toString(),
                "--export-csv", exportedCsv.toString()
        });

        assertEquals(0, exitCode);
        assertTrue(Files.exists(outputReport));
        assertTrue(Files.exists(exportedCsv));

        List<UtilityReadingRecord> restored = UtilityReadingRecord.readCsv(exportedCsv);
        assertEquals(3, restored.size());
        assertEquals("Електроенергія", restored.get(0).meter());
        assertEquals(LocalDate.of(2026, 9, 1), restored.get(0).date());
        assertEquals(145.5, restored.get(0).value());
        assertEquals(4.32, restored.get(0).tariff());
    }

    private enum SensorStatus {
        ACTIVE,
        OFFLINE
    }

    private static class BaseSensorRow {
        @CsvColumn("Код")
        private final String code;

        BaseSensorRow(String code) {
            this.code = code;
        }
    }

    private static final class CustomSensorRow extends BaseSensorRow {
        @CsvColumn("Стан")
        private final SensorStatus status;

        @CsvColumn("Опис")
        private final String label;

        @CsvColumn("Цикли")
        private final int cycles;

        @SuppressWarnings("unused")
        private final String internalNote;

        CustomSensorRow(String code, SensorStatus status, String label, int cycles, String internalNote) {
            super(code);
            this.status = status;
            this.label = label;
            this.cycles = cycles;
            this.internalNote = internalNote;
        }

        static SensorStatus parseStatus(String raw) throws DataStorageException {
            try {
                return SensorStatus.valueOf(raw);
            } catch (IllegalArgumentException exception) {
                throw new DataStorageException("Невідомий стан сенсора: " + raw, exception);
            }
        }
    }

    private static final class PlainObjectWithoutAnnotations {
        @SuppressWarnings("unused")
        private final String value = "plain";
    }
}
