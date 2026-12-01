package ua.lpnu.kzp;

import java.util.ArrayList;
import java.util.List;

/**
 * Документний CSV-парсер на основі машини станів із підтримкою екранування ком,
 * подвійних лапок та багаторядкових полів у лапках.
 */
public final class CsvParser {

    private CsvParser() {
    }

    /**
     * Розбирає один CSV-запис на список полів.
     *
     * @param line рядок CSV-запису
     * @return незмінний список розібраних полів
     * @throws DataStorageException якщо рядок має хибний синтаксис або не є одним записом
     */
    public static List<String> parse(String line) throws DataStorageException {
        List<List<String>> records = parseDocument(line);
        if (records.size() != 1) {
            throw new DataStorageException("Очікується один CSV-рядок, отримано записів: " + records.size());
        }
        return records.get(0);
    }

    /**
     * Розбирає весь CSV-документ на список логічних записів.
     *
     * <p>Перенесення рядка всередині подвійних лапок зберігаються як частина значення поля,
     * а поза лапками розділяють записи (підтримуються LF, CRLF і CR).</p>
     *
     * @param text повний текст CSV-документа
     * @return незмінний список записів, де кожен запис є незмінним списком полів
     * @throws DataStorageException якщо {@code text} дорівнює {@code null} або порушено правила лапок
     */
    public static List<List<String>> parseDocument(String text) throws DataStorageException {
        if (text == null) {
            throw new DataStorageException("CSV-документ не може бути null");
        }
        if (text.isEmpty()) {
            return List.of();
        }

        List<List<String>> records = new ArrayList<>();
        List<String> fields = new ArrayList<>();
        StringBuilder current = new StringBuilder();
        boolean quoted = false;
        boolean quoteClosed = false;

        for (int index = 0; index < text.length(); index++) {
            char symbol = text.charAt(index);
            if (symbol == '"' && !quoteClosed && !quoted && current.length() == 0) {
                quoted = true;
            } else if (symbol == '"' && quoted
                    && index + 1 < text.length()
                    && text.charAt(index + 1) == '"') {
                current.append('"');
                index++;
            } else if (symbol == '"' && quoted) {
                quoted = false;
                quoteClosed = true;
            } else if (symbol == ',' && !quoted) {
                fields.add(current.toString());
                current.setLength(0);
                quoteClosed = false;
            } else if ((symbol == '\r' || symbol == '\n') && !quoted) {
                fields.add(current.toString());
                records.add(List.copyOf(fields));
                fields = new ArrayList<>();
                current.setLength(0);
                quoteClosed = false;
                if (symbol == '\r' && index + 1 < text.length() && text.charAt(index + 1) == '\n') {
                    index++;
                }
            } else {
                if (quoteClosed) {
                    throw new DataStorageException(
                            "Символ після закритих CSV-лапок у позиції " + index);
                }
                current.append(symbol);
            }
        }

        if (quoted) {
            throw new DataStorageException("Незакриті CSV-лапки у документі");
        }
        if (!fields.isEmpty() || current.length() > 0 || quoteClosed) {
            fields.add(current.toString());
            records.add(List.copyOf(fields));
        }
        return List.copyOf(records);
    }
}
