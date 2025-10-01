import sys
import os
sys.path.append("../app/")

# Теперь импорт
from exportinfile.exportinfile import export_sqlite_to_excel
from importfromfile.importfromfile import import_excel_to_db
from verification.verification import verification_paths
from metadata.metadata import process_database
from database.session import DatabaseManager
import configparser
from flask import Flask, jsonify, request, send_file
from flask_cors import CORS
import sqlite3
import json
import os

import configparser

# Создаем объект конфигурации
config = configparser.ConfigParser()

# Чтение конфигурации
config.read('../app/config.ini')

app = Flask(__name__)
CORS(app)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB_DIR = os.path.join(BASE_DIR, "database")
SQLITE_DB_PATH = 'C:/Users/Вероника/ReactFolder/ipc2/database/system.sqlite'

@app.route('/api/tables', methods=['GET'])
def handle_tables():
    conn = None
    try:
        conn = sqlite3.connect(SQLITE_DB_PATH)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT name 
            FROM sqlite_master 
            WHERE type='table' 
            AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """)

        tables = [row[0] for row in cursor.fetchall()]
        return jsonify(tables)

    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if conn:
            conn.close()

@app.route('/api/tables/<string:tableName>', methods=['GET'])
def handle_table(tableName):
    conn = None
    try:
        conn = sqlite3.connect(SQLITE_DB_PATH)
        conn.row_factory = sqlite3.Row
        db = conn.cursor()

        filters_json = request.args.get('filters', default='[]')
        page = request.args.get('page', default=1, type=int)
        per_page = request.args.get('per_page', default=20, type=int)
        offset = (page - 1) * per_page

        db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (tableName,))
        if not db.fetchone():
            return jsonify({'error': f'Таблица {tableName} не найдена'}), 404

        db.execute(f"PRAGMA foreign_key_list({tableName})")
        foreign_keys = db.fetchall()

        db.execute(f"PRAGMA table_info({tableName})")
        columns_info = db.fetchall()
        columns = [column['name'] for column in columns_info]

        select_fields = [f"{tableName}.*"]
        join_clauses = []
        additional_columns = []

        for fk in foreign_keys:
            ref_table = fk['table']
            from_col = fk['from']
            to_col = "id"

            db.execute(f"PRAGMA table_info({ref_table})")
            ref_table_columns = [col[1] for col in db.fetchall()]
            if 'name' in ref_table_columns:
                join_clauses.append(
                    f"LEFT JOIN {ref_table} ON {tableName}.{from_col} = {ref_table}.{to_col}"
                )
                select_fields.append(f"COALESCE({ref_table}.name, NULL) AS {from_col}_name")
                additional_columns.append(f"{from_col}_name")

        # Разбираем JSON строку с фильтрами
        try:
            filters = json.loads(filters_json)
            if not isinstance(filters, list):
                raise ValueError("Filters must be a list of objects")
        except json.JSONDecodeError:
            return jsonify({'error': 'Invalid JSON for filters'}), 400
        except ValueError as e:
            return jsonify({'error': str(e)}), 400

        # Формируем WHERE clause и параметры
        where_clauses = []
        params = {
            "limit": per_page,
            "offset": offset,
        }

        param_counter = 0  # Глобальный счётчик для уникальных имён параметров

        if filters:
            for filter_obj in filters:
                if isinstance(filter_obj, dict) and len(filter_obj) == 1:
                    column, value = next(iter(filter_obj.items()))
                    # Обработка IN (массив)
                    if isinstance(value, dict) and 'in' in value:
                        ids = value['in']
                        if ids:
                            placeholders = []
                            for id_val in ids:
                                param_name = f'in_{param_counter}'
                                params[param_name] = id_val  # Каждый ID — отдельный параметр
                                placeholders.append(f':{param_name}')
                                param_counter += 1
                            where_clauses.append(f"{tableName}.{column} IN ({','.join(placeholders)})")
                    # Обработка диапазона дат
                    elif isinstance(value, dict):
                        conditions = []
                        if 'gte' in value:
                            param_name = f'gte_{param_counter}'
                            params[param_name] = value['gte']
                            conditions.append(f"{tableName}.{column} >= :{param_name}")
                            param_counter += 1
                        if 'lte' in value:
                            param_name = f'lte_{param_counter}'
                            params[param_name] = value['lte']
                            conditions.append(f"{tableName}.{column} <= :{param_name}")
                            param_counter += 1
                        if conditions:
                            where_clauses.append('(' + ' AND '.join(conditions) + ')')
                    # Обычные фильтры
                    else:
                        if column == 'id' or column.startswith('id_'):
                            param_name = f'{column}_{param_counter}'
                            params[param_name] = value
                            where_clauses.append(f"{tableName}.{column} = :{param_name}")
                            param_counter += 1
                        else:
                            param_name = f'{column}_{param_counter}'
                            params[param_name] = f"%{value}%"
                            where_clauses.append(f"LOWER({tableName}.{column}) LIKE LOWER(:{param_name})")
                            param_counter += 1
                else:
                    return jsonify({'error': 'Invalid filter format'}), 400

        where_clause = ""
        if where_clauses:
            where_clause = "WHERE " + " AND ".join(where_clauses)

        count_sql = f'SELECT COUNT(*) FROM {tableName} {" ".join(join_clauses)} {where_clause}'
        db.execute(count_sql, params)
        total_count = db.fetchone()[0]

        sql = f"""
            SELECT {', '.join(select_fields)}
            FROM {tableName}
            {' '.join(join_clauses)}
            {where_clause}
            LIMIT :limit OFFSET :offset
        """
        db.execute(sql, params)
        rows = db.fetchall()

        data = []
        for row in rows:
            row_dict = dict(row)
            for col in additional_columns:
                row_dict[col] = row[col] if col in row.keys() else None
            data.append(row_dict)

        return jsonify({
            'table': tableName,
            'columns': columns + additional_columns,
            'data': data,
            'total': total_count,
            'page': page,
            'per_page': per_page,
            'total_pages': (total_count + per_page - 1) // per_page,
            'foreign_keys': [dict(fk) for fk in foreign_keys]
        })

    except sqlite3.Error as e:
        print(f"Ошибка базы данных: {e}")
        return jsonify({'error': str(e)}), 500
    except Exception as e:
        print(f"Неожиданная ошибка: {e}")
        return jsonify({'error': 'Внутренняя ошибка сервера'}), 500
    finally:
        if conn:
            conn.close()

@app.route('/api/tables/search', methods=['POST'])
def search_table():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No JSON data provided'}), 400

    tableName = data.get('table')
    filters = data.get('filters', [])
    page = data.get('page', 1)
    per_page = data.get('per_page', 20)
    search_query = data.get('search', '')

    if not tableName:
        return jsonify({'error': 'Table name is required'}), 400

    conn = None
    try:
        conn = sqlite3.connect(SQLITE_DB_PATH)
        conn.row_factory = sqlite3.Row
        db = conn.cursor()

        # Проверка существования таблицы
        db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (tableName,))
        if not db.fetchone():
            return jsonify({'error': f'Таблица {tableName} не найдена'}), 404

        # Получение информации о таблице (как раньше)
        db.execute(f"PRAGMA foreign_key_list({tableName})")
        foreign_keys = db.fetchall()

        db.execute(f"PRAGMA table_info({tableName})")
        columns_info = [col[1] for col in db.fetchall()]

        select_fields = [f"{tableName}.*"]
        join_clauses = []
        additional_columns = []

        for fk in foreign_keys:
            ref_table = fk['table']
            from_col = fk['from']
            to_col = "id"

            db.execute(f"PRAGMA table_info({ref_table})")
            ref_table_columns = [col[1] for col in db.fetchall()]
            if 'name' in ref_table_columns:
                join_clauses.append(
                    f"LEFT JOIN {ref_table} ON {tableName}.{from_col} = {ref_table}.{to_col}"
                )
                select_fields.append(f"COALESCE({ref_table}.name, NULL) AS {from_col}_name")
                additional_columns.append(f"{from_col}_name")

        # Формируем WHERE и params
        where_clauses = []
        params = []

        if filters:
            for filter_obj in filters:
                if not isinstance(filter_obj, dict) or len(filter_obj) != 1:
                    continue  # Пропускаем некорректные фильтры

                column, value = next(iter(filter_obj.items()))

                # Пропускаем, если значение пустое или пустой массив
                if value is None or value == "" or (isinstance(value, list) and len(value) == 0):
                    continue

                # Обработка IN (массив)
                if isinstance(value, dict) and 'in' in value:
                    ids = value['in']
                    if ids and len(ids) > 0:  # Проверяем, что массив не пустой
                        placeholders = ','.join(['?'] * len(ids))
                        where_clauses.append(f"{tableName}.{column} IN ({placeholders})")
                        params.extend(ids)
                    else:
                        continue  # Пропускаем пустой IN
                # Обработка диапазона дат
                elif isinstance(value, dict):
                    conditions = []
                    if 'gte' in value:
                        conditions.append(f"{tableName}.{column} >= ?")
                        params.append(value['gte'])
                    if 'lte' in value:
                        conditions.append(f"{tableName}.{column} <= ?")
                        params.append(value['lte'])
                    if conditions:
                        where_clauses.append('(' + ' AND '.join(conditions) + ')')
                # Обычные фильтры
                else:
                    if column == 'id' or column.startswith('id_'):
                        where_clauses.append(f"{tableName}.{column} = ?")
                        params.append(value)
                    else:
                        where_clauses.append(f"LOWER({tableName}.{column}) LIKE LOWER(?)")
                        params.append(f"%{value}%")

        where_clause = "WHERE " + " AND ".join(where_clauses) if where_clauses else ""

        # Подсчёт общего количества
        count_sql = f"SELECT COUNT(*) FROM {tableName} {' '.join(join_clauses)} {where_clause}"
        db.execute(count_sql, params)
        total_count = db.fetchone()[0]

        # Основной запрос
        offset = (page - 1) * per_page
        sql = f"""
            SELECT {', '.join(select_fields)}
            FROM {tableName}
            {' '.join(join_clauses)}
            {where_clause}
            LIMIT ? OFFSET ?
        """
        db.execute(sql, params + [per_page, offset])
        rows = db.fetchall()

        data = [dict(row) for row in rows]

        return jsonify({
            'table': tableName,
            'columns': columns_info + additional_columns,
            'data': data,
            'total': total_count,
            'page': page,
            'per_page': per_page,
            'total_pages': (total_count + per_page - 1) // per_page,
        })

    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'error': str(e)}), 500
    finally:
        if conn:
            conn.close()

@app.route('/api/tables/<string:tableName>/<int:id>', methods=['GET'])
def get_table_item(tableName, id):
    conn = None
    try:
        conn = sqlite3.connect(SQLITE_DB_PATH)
        conn.row_factory = sqlite3.Row
        db = conn.cursor()

        db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (tableName,))
        if not db.fetchone():
            return jsonify({'error': f'Таблица {tableName} не найдена'}), 404

        db.execute(f"PRAGMA foreign_key_list({tableName})")
        foreign_keys = db.fetchall()

        db.execute(f"PRAGMA table_info({tableName})")
        columns_info = db.fetchall()
        columns = [column['name'] for column in columns_info]

        select_fields = [f"{tableName}.*"]
        join_clauses = []
        additional_columns = []

        for fk in foreign_keys:
            ref_table = fk['table']
            from_col = fk['from']
            to_col = fk['to']

            db.execute(f"PRAGMA table_info({ref_table})")
            ref_table_columns = [col[1] for col in db.fetchall()]
            if 'name' in ref_table_columns:
                join_clauses.append(
                    f"LEFT JOIN {ref_table} ON {tableName}.{from_col} = {ref_table}.{to_col}"
                )
                select_fields.append(f"COALESCE({ref_table}.name, NULL) AS {from_col}_name")
                additional_columns.append(f"{from_col}_name")

        sql = f"""
            SELECT {', '.join(select_fields)}
            FROM {tableName}
            {' '.join(join_clauses)}
            WHERE {tableName}.id = ?
            LIMIT 1
        """

        db.execute(sql, (id,))
        row = db.fetchone()

        if not row:
            return jsonify({'error': 'Запись не найдена'}), 404

        result = dict(row)
        for col in additional_columns:
            result[col] = row[col] if col in row.keys() else None

        return jsonify(result)

    except sqlite3.Error as e:
        print(f"Ошибка базы данных: {e}")
        return jsonify({'error': str(e)}), 500
    except Exception as e:
        print(f"Неожиданная ошибка: {e}")
        return jsonify({'error': 'Внутренняя ошибка сервера'}), 500
    finally:
        if conn:
            conn.close()

@app.route('/api/tables/<string:tableName>/<int:id>', methods=['PUT'])
def update_table_item(tableName, id):
    conn = None
    try:
        conn = sqlite3.connect(SQLITE_DB_PATH)
        db = conn.cursor()

        db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (tableName,))
        if not db.fetchone():
            return jsonify({'error': f'Таблица {tableName} не найдена'}), 404

        update_data = request.get_json()
        if not update_data:
            return jsonify({'error': 'Необходимо передать данные для обновления'}), 400

        db.execute(f"PRAGMA table_info({tableName})")
        columns_info = db.fetchall()
        column_names = [column[1] for column in columns_info]

        invalid_fields = [field for field in update_data.keys() if field not in column_names]
        if invalid_fields:
            return jsonify({'error': f'Неверные поля: {", ".join(invalid_fields)}'}), 400

        set_clause = ", ".join([f"{field} = ?" for field in update_data.keys()])
        sql = f"UPDATE {tableName} SET {set_clause} WHERE id = ?"

        params = list(update_data.values()) + [id]
        db.execute(sql, params)
        conn.commit()

        if db.rowcount == 0:
            return jsonify({'error': 'Запись не найдена или данные не изменились'}), 404

        db.execute(f"SELECT * FROM {tableName} WHERE id = ?", (id,))
        updated_row = db.fetchone()

        if not updated_row:
            return jsonify({'error': 'Запись не найдена после обновления'}), 404

        column_names = [column[1] for column in columns_info]
        updated_dict = dict(zip(column_names, updated_row))

        return jsonify(updated_dict)

    except sqlite3.Error as e:
        if conn:
            conn.rollback()
        print(f"Ошибка базы данных: {e}")
        return jsonify({'error': str(e)}), 500
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Неожиданная ошибка: {e}")
        return jsonify({'error': 'Внутренняя ошибка сервера'}), 500
    finally:
        if conn:
            conn.close()

@app.route('/api/tables/<string:tableName>', methods=['POST'])
def create_table_item(tableName):
    conn = None
    try:
        conn = sqlite3.connect(SQLITE_DB_PATH)
        db = conn.cursor()

        db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (tableName,))
        if not db.fetchone():
            return jsonify({'error': f'Таблица {tableName} не найдена'}), 404

        data = request.get_json()
        if not data:
            return jsonify({'error': 'Необходимо передать данные для создания'}), 400

        db.execute(f"PRAGMA table_info({tableName})")
        columns_info = db.fetchall()
        column_names = [column[1] for column in columns_info]

        invalid_fields = [field for field in data.keys() if field not in column_names]
        if invalid_fields:
            return jsonify({'error': f'Неверные поля: {", ".join(invalid_fields)}'}), 400

        fields = ", ".join(data.keys())
        placeholders = ", ".join(["?" for _ in data])
        sql = f"INSERT INTO {tableName} ({fields}) VALUES ({placeholders})"

        db.execute(sql, list(data.values()))
        conn.commit()

        new_id = db.lastrowid

        db.execute(f"PRAGMA table_info({tableName})")
        columns_info = db.fetchall()
        column_names = [column[1] for column in columns_info]

        db.execute(f"SELECT * FROM {tableName} WHERE rowid = ?", (new_id,))
        new_row = db.fetchone()

        if not new_row:
            return jsonify({'error': 'Не удалось получить созданную запись'}), 500

        new_record = dict(zip(column_names, new_row))

        return jsonify(new_record), 201

    except sqlite3.Error as e:
        if conn:
            conn.rollback()
        print(f"Ошибка базы данных: {e}")
        return jsonify({'error': str(e)}), 500
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Неожиданная ошибка: {e}")
        return jsonify({'error': 'Внутренняя ошибка сервера'}), 500
    finally:
        if conn:
            conn.close()

@app.route('/api/tables/<string:table_name>/schema', methods=['GET'])
def get_table_schema(table_name):
    conn = None
    try:
        conn = sqlite3.connect(SQLITE_DB_PATH)
        cursor = conn.cursor()

        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table_name,))
        if not cursor.fetchone():
            return jsonify({'error': f'Table {table_name} not found'}), 404

        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = []
        for column in cursor.fetchall():
            col_info = {
                'name': column[1],
                'type': column[2],
                'not_null': bool(column[3]),
                'default_value': column[4],
                'primary_key': bool(column[5])
            }
            columns.append(col_info)

        cursor.execute(f"PRAGMA index_list({table_name})")
        indexes = []
        for index in cursor.fetchall():
            index_info = {
                'name': index[1],
                'unique': bool(index[2])
            }
            cursor.execute(f"PRAGMA index_info({index[1]})")
            index_info['columns'] = [col[2] for col in cursor.fetchall()]
            indexes.append(index_info)

        cursor.execute(f"PRAGMA foreign_key_list({table_name})")
        foreign_keys = []
        for fk in cursor.fetchall():
            fk_info = {
                'from_column': fk[3],
                'to_table': fk[2],
                'to_column': fk[4],
                'on_update': fk[5],
                'on_delete': fk[6]
            }
            foreign_keys.append(fk_info)

            cursor.execute(f"PRAGMA table_info({fk[2]})")
            for col in cursor.fetchall():
                if col[1] == 'name':
                    joined_col_info = {
                        'name': f"{fk[3]}_name",
                        'type': col[2],
                        'not_null': False,
                        'default_value': None,
                        'primary_key': False,
                        'from_table': fk[2],
                        'from_column': col[1]
                    }
                    columns.append(joined_col_info)
                    break

        return jsonify({
            'table': table_name,
            'columns': columns,
            'indexes': indexes,
            'foreign_keys': foreign_keys
        })

    except sqlite3.Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if conn:
            conn.close()

@app.route('/api/tables/columns/<string:tableName>', methods=['GET'])
def handle_table_columns(tableName):
    conn = None
    try:
        conn = sqlite3.connect(SQLITE_DB_PATH)
        conn.row_factory = sqlite3.Row
        db = conn.cursor()

        db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (tableName,))
        if not db.fetchone():
            return jsonify({'error': f'Таблица {tableName} не найдена'}), 404

        db.execute(f"PRAGMA table_info({tableName})")
        columns = [column[1] for column in db.fetchall()]

        return jsonify(columns)

    except sqlite3.Error as e:
        print(f"Ошибка базы данных: {e}")
        return jsonify({'error': str(e)}), 500
    except Exception as e:
        print(f"Неожиданная ошибка: {e}")
        return jsonify({'error': 'Внутренняя ошибка сервера'}), 500
    finally:
        if conn:
            conn.close()

@app.route('/api/image')
def serve_image():
    filepath = request.args.get('name')
    if not filepath:
        return jsonify({'error': 'Параметр name обязателен'}), 400

    try:
        abs_path = os.path.abspath(filepath)
    except Exception:
        return jsonify({'error': 'Некорректный путь'}), 400

    allowed = True

    if not allowed:
        return jsonify({'error': 'Доступ к этой папке запрещён'}), 403

    if not os.path.exists(abs_path):
        return jsonify({'error': 'Файл не найден'}), 404

    if not os.path.isfile(abs_path):
        return jsonify({'error': 'Путь ведёт не на файл'}), 400

    return send_file(abs_path, mimetype='image/jpeg')

@app.route('/api/tables/TableComments/columns', methods=['GET'])
def get_table_columns():
    """
    Возвращает список колонок и их русских названий для указанной таблицы.
    Пример запроса: /api/tables/TableComments/columns?table_name=Block
    """
    table_name = request.args.get('table_name')

    if not table_name:
        return jsonify({'error': 'Параметр table_name обязателен'}), 400

    conn = None
    try:
        conn = sqlite3.connect(SQLITE_DB_PATH)
        conn.row_factory = sqlite3.Row
        db = conn.cursor()

        # Запрос: выбрать только строки, где table_name совпадает с параметром
        db.execute("""
            SELECT column_name, comment 
            FROM TableComments 
            WHERE table_name = ?
        """, (table_name,))

        rows = db.fetchall()

        # Преобразуем в список словарей
        result = [
            {
                "column_name": row["column_name"],
                "comment": row["comment"]
            }
            for row in rows
        ]

        return jsonify(result)

    except sqlite3.Error as e:
        print(f"Ошибка базы данных: {e}")
        return jsonify({'error': 'Ошибка базы данных'}), 500
    finally:
        if conn:
            conn.close()

@app.route('/api/import', methods=['POST'])
def import_from_excel():
    db_manager = DatabaseManager()
    db_manager.initialize_database()
    config = configparser.ConfigParser()
    config.read('../app/config.ini')

    # Получаем текущий путь, если секция существует
    if config.has_section('excel') and config.has_option('excel', 'excel_name'):
        excel_path = config.get('excel', 'excel_name')
    else:
        excel_path = '../tests/excel_file/DataFile4.xlsm'

    print(excel_path)

    import_excel_to_db(db_manager, excel_path)
    process_database(config['images']['name_table'], 'path', db_manager)
    return jsonify("Импорт выполнен")

@app.route('/api/export', methods=['POST'])
def export_from_excel():
    db_manager = DatabaseManager()
    db_manager.initialize_database()
    export_sqlite_to_excel(db_manager)
    return jsonify("Экспорт выполнен")


@app.route('/api/verification', methods=['POST'])
def verificate_failes():
    print("=== ВЕРИФИКАЦИЯ СТАРТ ===")

    try:
        # ПРОСТО ПРОВЕРЯЕМ ЧТО ВООБЩЕ ДОХОДИТ ДО СЮДА
        print("1. Создаем db_manager")
        db_manager = DatabaseManager()

        print("2. Инициализируем БД")
        db_manager.initialize_database()

        print("3. Получаем конфиг")
        table_name = config['images']['name_table']
        path_column = config['images']['name_path']
        print(f"   Таблица: {table_name}, колонка: {path_column}")

        print("4. Запускаем верификацию")
        verification_paths(db_manager, table_name, path_column)

        print("5. Верификация завершена")
        return jsonify("Верификация выполнена")

    except Exception as e:
        print(f"❌ ОШИБКА: {e}")
        import traceback
        traceback.print_exc()  # ВЫВОДИМ ПОЛНЫЙ ТРЕЙСБЭК
        return jsonify({"error": str(e)}), 500

@app.route('/api/clear-db', methods=['GET'])
def clear_database():
    """
    Удаляет ВСЕ таблицы из базы данных (кроме sqlite_*).
    Используется только для разработки!
    """
    try:
        conn = sqlite3.connect(SQLITE_DB_PATH)
        cursor = conn.cursor()

        # Получаем список всех пользовательских таблиц
        cursor.execute("""
            SELECT name 
            FROM sqlite_master 
            WHERE type='table' 
            AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """)
        tables = cursor.fetchall()

        if not tables:
            return jsonify({"message": "База данных уже пуста"}), 200

        # Удаляем каждую таблицу
        for (table_name,) in tables:
            cursor.execute(f"DROP TABLE IF EXISTS {table_name}")
            print(f"Таблица '{table_name}' удалена")

        conn.commit()
        conn.close()

        return jsonify({
            "message": f"Успешно удалено {len(tables)} таблиц",
            "deleted_tables": [table[0] for table in tables]
        }), 200

    except Exception as e:
        return jsonify({"error": f"Ошибка при очистке БД: {str(e)}"}), 500


import os
import configparser
from flask import request, jsonify
import urllib.parse


def update_config_excel_path(new_path):
    """Безопасно обновляет только excel_name, сохраняя весь конфиг"""
    try:
        config = configparser.ConfigParser()
        # Сохраняем оригинальные регистры ключей
        config.optionxform = str
        config.read('../app/config.ini')

        # Убедимся, что секция excel существует
        if not config.has_section('excel'):
            config.add_section('excel')

        # Обновляем только excel_name, остальные ключи остаются нетронутыми
        config.set('excel', 'excel_name', new_path)

        # Сохраняем конфиг
        with open('../app/config.ini', 'w') as configfile:
            config.write(configfile)

        return True
    except Exception as e:
        print(f"Ошибка при обновлении конфига: {e}")
        return False


def fix_path_encoding(file_path):
    """Исправляет проблемы с кодировкой в путях"""
    try:
        # Если путь содержит искаженные кириллические символы
        if 'РЎ' in file_path or 'Рє' in file_path or 'РІ' in file_path:
            print(f"Обнаружена проблема с кодировкой в пути: {file_path}")

            # Пробуем исправить кодировку (Windows-1252 -> UTF-8)
            try:
                # Это типичная проблема когда UTF-8 читается как Windows-1252
                fixed_path = file_path.encode('windows-1252').decode('utf-8')
                print(f"Исправленный путь: {fixed_path}")

                # Проверяем, существует ли исправленный путь
                if os.path.exists(fixed_path):
                    return fixed_path
            except Exception as e:
                print(f"Не удалось исправить кодировку: {e}")

        # Если обычный путь, просто нормализуем его
        normalized = os.path.normpath(file_path)

        # Заменяем прямые слеши на обратные для Windows
        if os.name == 'nt':
            normalized = normalized.replace('/', '\\')

        return normalized

    except Exception as e:
        print(f"Ошибка при исправлении пути: {e}")
        return file_path


@app.route('/api/get-excel-path', methods=['GET'])
def get_excel_path():
    try:
        config = configparser.ConfigParser()
        config.read('../app/config.ini')

        # Получаем текущий путь, если секция существует
        if config.has_section('excel') and config.has_option('excel', 'excel_name'):
            excel_path = config.get('excel', 'excel_name')
        else:
            excel_path = ''  # значение по умолчанию

        return jsonify({'excel_path': excel_path})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/set-excel-path', methods=['POST'])
def set_excel_path():
    try:
        data = request.get_json()
        new_path = data.get('excel_path', '').strip()

        if not new_path:
            return jsonify({'error': 'Путь не может быть пустым'}), 400

        print(f"Получен путь от клиента: {new_path}")

        # Исправляем кодировку пути
        fixed_path = fix_path_encoding(new_path)
        print(f"Исправленный путь: {fixed_path}")

        # Проверяем существование файла
        if not os.path.exists(fixed_path):
            return jsonify({
                'error': f'Файл не существует: {fixed_path}',
                'received_path': new_path,
                'fixed_path': fixed_path
            }), 404

        # Проверяем, что это Excel файл
        if not fixed_path.lower().endswith(('.xlsx', '.xlsm', '.xls')):
            return jsonify({'error': 'Файл должен быть Excel файлом (.xlsx, .xlsm, .xls)'}), 400

        # Обновляем конфиг
        success = update_config_excel_path(fixed_path)

        if success:
            return jsonify({
                'success': True,
                'excel_path': fixed_path,
                'message': 'Путь успешно обновлен'
            })
        else:
            return jsonify({'error': 'Ошибка при сохранении конфигурации'}), 500

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/check-excel-file', methods=['POST'])
def check_excel_file():
    """Проверяет существование и доступность Excel файла"""
    try:
        data = request.get_json()
        excel_path = data.get('excel_path', '')

        if not excel_path:
            config = configparser.ConfigParser()
            config.read('../app/config.ini')
            excel_path = config.get('excel', 'excel_name', '')

        fixed_path = fix_path_encoding(excel_path)

        print(f"Проверка файла:")
        print(f"  Оригинальный путь: {excel_path}")
        print(f"  Исправленный путь: {fixed_path}")
        print(f"  Файл существует: {os.path.exists(fixed_path)}")

        exists = os.path.exists(fixed_path)
        readable = os.access(fixed_path, os.R_OK) if exists else False

        return jsonify({
            'exists': exists,
            'readable': readable,
            'original_path': excel_path,
            'fixed_path': fixed_path,
            'file_size': os.path.getsize(fixed_path) if exists else 0
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/load-excel', methods=['POST'])
def load_excel():
    try:
        data = request.get_json()
        excel_path = data.get('excel_path', '')

        if not excel_path:
            # Если путь не передан, берем из конфига
            config = configparser.ConfigParser()
            config.read('../app/config.ini')
            excel_path = config.get('excel', 'excel_name', '')

        # Исправляем кодировку пути
        fixed_path = fix_path_encoding(excel_path)

        print(f"Загрузка Excel файла:")
        print(f"  Оригинальный путь: {excel_path}")
        print(f"  Исправленный путь: {fixed_path}")
        print(f"  Файл существует: {os.path.exists(fixed_path)}")

        if not os.path.exists(fixed_path):
            return jsonify({
                'error': f'Файл не найден',
                'original_path': excel_path,
                'fixed_path': fixed_path
            }), 404

        # Читаем файл и отправляем как бинарные данные
        with open(fixed_path, 'rb') as f:
            excel_data = f.read()

        return excel_data, 200, {
            'Content-Type': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        }

    except Exception as e:
        print(f"Ошибка при загрузке Excel: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/save-excel', methods=['POST'])
def save_excel():
    try:
        # Получаем бинарные данные
        excel_data = request.get_data()

        # Получаем путь из конфига
        config = configparser.ConfigParser()
        config.read('../app/config.ini')
        excel_path = config.get('excel', 'excel_name')

        # Исправляем кодировку
        fixed_path = fix_path_encoding(excel_path)

        print(f"Сохранение Excel файла:")
        print(f"  Оригинальный путь: {excel_path}")
        print(f"  Исправленный путь: {fixed_path}")

        # Создаем резервную копию
        backup_path = fixed_path + '.backup'
        if os.path.exists(fixed_path):
            import shutil
            shutil.copy2(fixed_path, backup_path)

        # Сохраняем файл
        with open(fixed_path, 'wb') as f:
            f.write(excel_data)

        return jsonify({
            'success': True,
            'saved_path': fixed_path,
            'backup_path': backup_path,
            'message': 'Файл успешно сохранен'
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True)