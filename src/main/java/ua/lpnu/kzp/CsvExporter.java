package ua.lpnu.kzp;

import java.io.IOException;
import java.lang.reflect.Field;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.List;
import java.util.Objects;
import java.util.stream.Collectors;

/**
 * Універсальний рефлексивний експортер об'єктів із полями {@link CsvColumn} у UTF-8 CSV.
 *
 * <p>Експортер не прив'язаний до жодного конкретного доменного класу: структура стовпців
 * визначається виключно метаданими {@link CsvColumn}, відсортованими за іменами Java-полів.</p>
 */
public final class CsvExporter {

    private CsvExporter() {
    }

    /**
     * Записує заголовок і значення анотованих полів списку об'єктів у CSV-файл із кодуванням UTF-8.
     *
     * @param <T> тип записів
     * @param path шлях до вихідного CSV-файла
     * @param type клас записів, з якого зчитуються поля {@link CsvColumn}
     * @param records список записів для експорту (може бути порожнім)
     * @throws DataStorageException якщо клас не має анотованих полів, немає доступу до поля,
     *                              список містить {@code null} або сталася помилка запису файла
     */
    public static <T> void write(Path path, Class<T> type, List<? extends T> records)
            throws DataStorageException {
        Objects.requireNonNull(path, "Шлях до CSV не може бути null");
        Objects.requireNonNull(type, "Клас записів не може бути null");
        Objects.requireNonNull(records, "Список записів не може бути null");

        List<Field> fields = annotatedFields(type);
        if (fields.isEmpty()) {
            throw new DataStorageException(
                    "Клас %s не має полів з анотацією @CsvColumn".formatted(type.getSimpleName()));
        }

        String header = fields.stream()
                .map(field -> escape(field.getAnnotation(CsvColumn.class).value()))
                .collect(Collectors.joining(","));

        StringBuilder csv = new StringBuilder(header)
                .append(System.lineSeparator());

        for (T record : records) {
            if (record == null) {
                throw new DataStorageException("Список для CSV-експорту містить null-запис");
            }
            List<String> values = new ArrayList<>(fields.size());
            for (Field field : fields) {
                try {
                    values.add(escape(field.get(record)));
                } catch (IllegalAccessException exception) {
                    throw new DataStorageException(
                            "Не вдалося прочитати поле %s класу %s"
                                    .formatted(field.getName(), type.getSimpleName()),
                            exception);
                }
            }
            csv.append(String.join(",", values))
                    .append(System.lineSeparator());
        }

        try {
            Path parent = path.toAbsolutePath().getParent();
            if (parent != null) {
                Files.createDirectories(parent);
            }
            Files.writeString(
                    path,
                    csv.toString(),
                    StandardCharsets.UTF_8,
                    StandardOpenOption.CREATE,
                    StandardOpenOption.TRUNCATE_EXISTING,
                    StandardOpenOption.WRITE);
        } catch (IOException exception) {
            throw new DataStorageException(
                    "Не вдалося записати CSV у файл: %s".formatted(path),
                    exception);
        }
    }

    /**
     * Повертає всі анотовані поля класу та його суперкласів у детермінованому порядку за іменем.
     *
     * @param <T> досліджуваний тип
     * @param type клас для інспекції
     * @return незмінний список доступних полів
     * @throws DataStorageException якщо доступ до одного з полів заблоковано
     */
    static <T> List<Field> annotatedFields(Class<T> type) throws DataStorageException {
        List<Field> fields = new ArrayList<>();
        for (Class<?> current = type;
                current != null && current != Object.class;
                current = current.getSuperclass()) {
            fields.addAll(Arrays.stream(current.getDeclaredFields())
                    .filter(field -> field.isAnnotationPresent(CsvColumn.class))
                    .toList());
        }
        fields.sort(Comparator.comparing(Field::getName));
        for (Field field : fields) {
            if (!field.trySetAccessible()) {
                throw new DataStorageException(
                        "Немає доступу до поля %s класу %s"
                                .formatted(field.getName(), type.getSimpleName()));
            }
        }
        return List.copyOf(fields);
    }

    /**
     * Екранує значення поля за правилами RFC 4180 CSV.
     *
     * @param value значення поля (може бути {@code null})
     * @return коректне CSV-представлення значення
     */
    static String escape(Object value) {
        String text = Objects.toString(value, "");
        boolean needsQuotes = text.contains(",")
                || text.contains("\"")
                || text.contains("\r")
                || text.contains("\n");
        return needsQuotes
                ? "\"%s\"".formatted(text.replace("\"", "\"\""))
                : text;
    }
}
