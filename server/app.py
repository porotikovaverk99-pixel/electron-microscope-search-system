from flask import Flask, jsonify, request, g
from flask_cors import CORS
import sqlite3
import time
from functools import wraps

app = Flask(__name__)
CORS(app)

# Конфигурация БД
DATABASE = 'instance/app.db'
SQLITE_TIMEOUT = 10  # секунд

def get_db():
    """Получаем соединение с БД с таймаутом"""
    if 'db' not in g:
        g.db = sqlite3.connect(DATABASE, timeout=SQLITE_TIMEOUT)
        g.db.row_factory = sqlite3.Row
        # Включаем WAL-режим для лучшей параллельной работы
        g.db.execute('PRAGMA journal_mode=WAL')
    return g.db

def close_db(e=None):
    """Закрываем соединение при завершении запроса"""
    db = g.pop('db', None)
    if db is not None:
        db.close()

app.teardown_appcontext(close_db)

def db_operation(max_retries=3):
    """Декоратор для повторных попыток при блокировке БД"""
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return f(*args, **kwargs)
                except sqlite3.OperationalError as e:
                    if "locked" in str(e) and attempt < max_retries - 1:
                        time.sleep(0.5 * (attempt + 1))
                        continue
                    raise
        return wrapper
    return decorator

@app.route('/api/hello', methods=['GET'])
def hello():
    return jsonify({
        "message": "Привет от Flask-сервера!",
        "status": "success"
    })

@app.route('/api/employees', methods=['GET', 'POST'])
@db_operation()
def handle_employees():
    db = get_db()
    if request.method == 'GET':
        employees = db.execute('SELECT * FROM employees').fetchall()
        return jsonify([dict(emp) for emp in employees])

    elif request.method == 'POST':
        data = request.get_json()
        if not data or 'surname' not in data or 'name' not in data:
            return jsonify({"error": "Фамилия и имя обязательны"}), 400

        cursor = db.cursor()
        cursor.execute(
            'INSERT INTO employees (surname, name, patronymic) VALUES (?, ?, ?)',
            (data['surname'], data['name'], data.get('patronymic')))
        db.commit()
        return jsonify({"id": cursor.lastrowid}), 201

@app.route('/api/employees/<int:id>', methods=['GET', 'PUT', 'DELETE'])
@db_operation()
def handle_employee(id):
    db = get_db()
    if request.method == 'GET':
        employee = db.execute(
            'SELECT * FROM employees WHERE id = ?', (id,)
        ).fetchone()
        if not employee:
            return jsonify({"error": "Сотрудник не найден"}), 404
        return jsonify(dict(employee))

    elif request.method == 'PUT':
        data = request.get_json()
        db.execute(
            '''UPDATE employees 
               SET surname = ?, name = ?, patronymic = ?
               WHERE id = ?''',
            (data['surname'], data['name'], data.get('patronymic'), id))
        db.commit()
        return jsonify({"status": "updated"})

    elif request.method == 'DELETE':
        db.execute('DELETE FROM employees WHERE id = ?', (id,))
        db.commit()
        return jsonify({"status": "deleted"})

if __name__ == '__main__':
    app.run(debug=True, port=5000)