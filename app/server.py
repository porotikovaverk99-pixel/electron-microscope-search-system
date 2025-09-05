import sqlite3

# Путь к вашей базе данных SQLite
SQLITE_DB_PATH = 'C:/Users/Вероника/ReactFolder/ipc/database/system.sqlite'

# Старый и новый путь
OLD_PATH = '/images/export.svg'
NEW_PATH = 'C:/Users/Вероника/Pictures/Снимок экрана 2025-05-07 182416.png'

# Подключение к базе данных
conn = None
try:
    conn = sqlite3.connect(SQLITE_DB_PATH)
    cursor = conn.cursor()

    # Проверяем, сколько записей будет обновлено
    cursor.execute("SELECT COUNT(*) FROM Images WHERE path = ?", (OLD_PATH,))
    count = cursor.fetchone()[0]

    if count == 0:
        print(f"❌ Не найдено записей с path = '{OLD_PATH}'. Ничего обновлять не нужно.")
    else:
        # Выполняем обновление
        cursor.execute("UPDATE Images SET path = ? WHERE path = ?", (NEW_PATH, OLD_PATH))
        conn.commit()
        print(f"✅ Успешно обновлено {count} записей.")
        print(f"   Было: {OLD_PATH}")
        print(f"   Стало: {NEW_PATH}")

        # Показать пример обновлённой записи
        cursor.execute("SELECT id, path FROM Images WHERE path = ? LIMIT 1", (NEW_PATH,))
        example = cursor.fetchone()
        if example:
            print(f"   Пример: id={example[0]}, path={example[1]}")

except sqlite3.Error as e:
    print(f"❌ Ошибка при работе с базой данных: {e}")
    if conn:
        conn.rollback()
finally:
    if conn:
        conn.close()
        print("🔌 Соединение с базой данных закрыто.")