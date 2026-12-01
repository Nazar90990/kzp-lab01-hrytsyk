package ua.lpnu.kzp;

/**
 * Повідомляє про помилку зберігання даних, розбору CSV або рефлексії.
 */
public class DataStorageException extends Exception {

    private static final long serialVersionUID = 1L;

    /**
     * Створює виняток із зрозумілим повідомленням про операцію.
     *
     * @param message опис помилки
     */
    public DataStorageException(String message) {
        super(message);
    }

    /**
     * Створює виняток із повідомленням та збереженою першопричиною.
     *
     * @param message опис помилки
     * @param cause першопричина помилки (наприклад, {@code IOException} або {@code NumberFormatException})
     */
    public DataStorageException(String message, Throwable cause) {
        super(message, cause);
    }
}
