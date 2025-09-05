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

        execute_sql(conn, """
                CREATE TABLE IF NOT EXISTS themes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,   
                    name VARCHAR(50)     
                )
                """)

        execute_sql(conn, """
                        CREATE TABLE IF NOT EXISTS resins (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,   
                            name VARCHAR(50)     
                        )
                        """)

        execute_sql(conn, """
                                CREATE TABLE IF NOT EXISTS retainers (
                                    id INTEGER PRIMARY KEY AUTOINCREMENT,   
                                    name VARCHAR(50)     
                                )
                                """)

        execute_sql(conn, """
                                        CREATE TABLE IF NOT EXISTS blocks (
                                            id INTEGER PRIMARY KEY AUTOINCREMENT,   
                                            theme INTEGER,
                                            resin INTEGER,
                                            retainer INTEGER,
                                            date DATE     
                                        )
                                        """)

    finally:
        if conn:
            conn.close()

init_db()

