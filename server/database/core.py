import sqlite3
from sqlite3 import Error
import os

def get_db_path():
    return os.path.join(os.path.dirname(__file__), '../instance/app.db')

def create_connection():
    try:
        conn = sqlite3.connect(get_db_path())
        conn.row_factory = sqlite3.Row
        return conn
    except Error as e:
        print(f"Database connection error: {e}")
        raise

def execute_sql(conn, sql, params=()):
    try:
        cursor = conn.cursor()
        cursor.execute(sql, params)
        conn.commit()
        return cursor
    except Error as e:
        print(f"SQL error: {e}")
        conn.rollback()
        raise
