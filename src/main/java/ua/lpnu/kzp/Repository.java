package ua.lpnu.kzp;

import java.util.ArrayList;
import java.util.List;
import java.util.Objects;
import java.util.function.Predicate;

/**
 * Типобезпечне параметризоване сховище об'єктів у пам'яті.
 *
 * @param <T> тип елементів, що зберігаються у сховищі
 */
public final class Repository<T> {

    private final List<T> items = new ArrayList<>();

    /**
     * Створює порожнє сховище.
     */
    public Repository() {
    }

    /**
     * Додає непорожній запис до сховища.
     *
     * @param item запис для збереження
     * @throws NullPointerException якщо {@code item} дорівнює {@code null}
     */
    public void add(T item) {
        items.add(Objects.requireNonNull(item, "Запис не може бути null"));
    }

    /**
     * Повертає незмінний знімок усіх записів сховища.
     *
     * @return незмінний список записів у порядку додавання
     */
    public List<T> all() {
        return List.copyOf(items);
    }

    /**
     * Повертає незмінний список записів, що задовольняють задану умову.
     *
     * @param condition предикат відбору записів
     * @return незмінний список знайдених записів
     * @throws NullPointerException якщо {@code condition} дорівнює {@code null}
     */
    public List<T> find(Predicate<? super T> condition) {
        Objects.requireNonNull(condition, "Умова пошуку не може бути null");
        return items.stream()
                .filter(condition)
                .toList();
    }
}
