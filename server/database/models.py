from core import create_connection, execute_sql

def init_db():
    conn = None
    try:
        conn = create_connection()

        execute_sql(conn, """
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            surname VARCHAR(50) NOT NULL,   
            name VARCHAR(50) NOT NULL,     
            patronymic VARCHAR(50)     
        )
        """)

    finally:
        if conn:
            conn.close()

init_db()

