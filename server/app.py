from flask import Flask, jsonify, request, send_file
from flask_cors import CORS
import sqlite3
import json
import os

app = Flask(__name__)
CORS(app)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB_DIR = os.path.join(BASE_DIR, "database")
SQLITE_DB_PATH = 'C:/Users/Вероника/ReactFolder/ipc/database/system.sqlite'

@app.route('/api/hello', methods=['GET'])
def hello():
    return jsonify({
        "message": "Привет от Flask-сервера!",
        "status": "success"
    })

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
            to_col = fk['to']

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
                            where_clauses.append(f"{tableName}.{column} LIKE :{param_name}")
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
            to_col = fk['to']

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
                        where_clauses.append(f"{tableName}.{column} LIKE ?")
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
    filepath = request.args.get('path')
    if not filepath:
        return jsonify({'error': 'Параметр path обязателен'}), 400

    ALLOWED_ROOTS = [
        'C:\\Users\\Вероника\\ReactFolder\\ipc\\public\\images',
        'C:\\Users\\Вероника\\Pictures',
        'C:\\Projects\\Images',
    ]

    try:
        abs_path = os.path.abspath(filepath)
    except Exception:
        return jsonify({'error': 'Некорректный путь'}), 400

    allowed = False
    for root in ALLOWED_ROOTS:
        if abs_path.startswith(os.path.abspath(root)):
            allowed = True
            break

    if not allowed:
        return jsonify({'error': 'Доступ к этой папке запрещён'}), 403

    if not os.path.exists(abs_path):
        return jsonify({'error': 'Файл не найден'}), 404

    if not os.path.isfile(abs_path):
        return jsonify({'error': 'Путь ведёт не на файл'}), 400

    return send_file(abs_path, mimetype='image/jpeg')

if __name__ == '__main__':
    app.run(debug=True)