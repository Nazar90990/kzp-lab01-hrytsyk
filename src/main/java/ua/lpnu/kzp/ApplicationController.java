package ua.lpnu.kzp;

import java.io.IOException;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/** Керує читанням даних, зберіганням у {@link Repository}, обробкою записів, звітом і CSV-експортом. */
final class ApplicationController {

    int run(Path input, Path output) {
        return run(input, output, null);
    }

    int run(Path input, Path output, Path exportCsv) {
        List<String> lines;
        try {
            lines = FileReport.readLines(input);
        } catch (IOException exception) {
            System.err.printf("Помилка читання файлу %s: %s%n", input, exception.getMessage());
            return 1;
        }

        Repository<UtilityReading> repository = new Repository<>();
        List<String> errors = new ArrayList<>();
        for (int index = 0; index < lines.size(); index++) {
            try {
                repository.add(UtilityReading.fromCsv(lines.get(index)));
            } catch (IllegalArgumentException exception) {
                errors.add("Рядок %d: %s".formatted(index + 1, exception.getMessage()));
            }
        }

        List<UtilityReading> records = repository.all();
        UtilityReportCalculator.Summary summary = UtilityReportCalculator.calculate(records);
        String report = ReportFormatter.format(summary, errors);
        System.out.print(report);

        try {
            FileReport.writeReport(output, report);
            System.out.printf("Звіт успішно записано у файл: %s%n", output);
        } catch (IOException exception) {
            System.err.printf("Помилка запису файлу звіту: %s%n", exception.getMessage());
            return 1;
        }

        if (exportCsv != null) {
            Repository<UtilityReadingRecord> exportRepository = new Repository<>();
            for (UtilityReading reading : records) {
                exportRepository.add(UtilityReadingRecord.fromUtilityReading(reading));
            }
            try {
                CsvExporter.write(exportCsv, UtilityReadingRecord.class, exportRepository.all());
                List<UtilityReadingRecord> restored = UtilityReadingRecord.readCsv(exportCsv);
                boolean roundTripEqual = exportRepository.all().equals(restored);
                System.out.printf("CSV експортовано у файл: %s (записів: %d, round-trip: %s)%n",
                        exportCsv, restored.size(), roundTripEqual);
            } catch (DataStorageException exception) {
                System.err.printf("Помилка CSV-експорту %s: %s%n", exportCsv, exception.getMessage());
                return 1;
            }
        }
        return 0;
    }
}
