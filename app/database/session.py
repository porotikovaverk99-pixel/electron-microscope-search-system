import os
from contextlib import contextmanager
from typing import Generator, Optional
from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import sessionmaker, scoped_session
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.engine import Engine
from datetime import datetime
from app.utils.logger import sql_logger

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB_DIR = os.path.join(BASE_DIR, "database")
SQLITE_DB_PATH = os.path.join(DB_DIR, "system.sqlite")
SQLITE_URL = f"sqlite:///{SQLITE_DB_PATH}"

def setup_sql_logging():
    @event.listens_for(Engine, "before_cursor_execute")
    def before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
        conn.info.setdefault('query_start_time', []).append(datetime.now())
        sql_logger.debug(f"SQL START:\n{statement}", extra={
            "params": parameters,
            "executemany": executemany
        })

    @event.listens_for(Engine, "after_cursor_execute")
    def after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
        duration = datetime.now() - conn.info['query_start_time'].pop(-1)
        sql_logger.debug(f"SQL FINISHED ({duration.total_seconds():.3f}s)", extra={
            "duration": duration.total_seconds(),
            "rowcount": cursor.rowcount
        })


# Инициализация движка БД
engine = create_engine(
    SQLITE_URL,
    connect_args={"check_same_thread": False},
    pool_pre_ping=True,
    echo=False
)

setup_sql_logging()

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    expire_on_commit=False
)

ScopedSession = scoped_session(SessionLocal)
Base = declarative_base()

@contextmanager
def get_db(session_id: Optional[str] = None) -> Generator:
    session_id = session_id or f"sess-{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
    db = ScopedSession()

    sql_logger.info(f"Открытие сессии БД", extra={
        "session_id": session_id,
        "db_url": SQLITE_URL
    })
    try:
        yield db
        db.commit()
        sql_logger.info("Транзакция успешно зафиксирована", extra={
            "session_id": session_id,
            "changes": db.new,
            "updates": db.dirty
        })
    except Exception as e:
        db.rollback()
        sql_logger.error("Ошибка транзакции, выполнен откат", extra={
            "session_id": session_id,
            "error": str(e),
            "error_type": type(e).__name__
        })
        raise
    finally:
        db.close()
        sql_logger.info("Сессия БД закрыта", extra={
            "session_id": session_id
        })


def init_db():
    try:
        os.makedirs(DB_DIR, exist_ok=True)

        start_time = datetime.now()
        Base.metadata.create_all(bind=engine)

        sql_logger.info("Структура БД успешно инициализирована", extra={
            "tables": list(Base.metadata.tables.keys()),
            "duration": (datetime.now() - start_time).total_seconds(),
            "db_path": SQLITE_DB_PATH,
            "db_size": os.path.getsize(SQLITE_DB_PATH) if os.path.exists(SQLITE_DB_PATH) else 0
        })

    except Exception as e:
        sql_logger.critical("Ошибка инициализации БД", extra={
            "error": str(e),
            "error_type": type(e).__name__
        })
        raise


def health_check() -> bool:
    try:
        with get_db() as db:
            tables = db.execute(text("SELECT name FROM sqlite_master WHERE type='table';"))
            print("Таблицы в БД:", [t[0] for t in tables])
            columns = db.execute(text("PRAGMA table_info('Изображения');"))
            print("Таблицы в БД:", [t for t in columns])
            sql_logger.debug("Проверка БД: успешно")
            return True
    except Exception as e:
        print(str(e))
        sql_logger.error("Ошибка подключения к БД", extra={
            "error": str(e),
            "error_type": type(e).__name__
        })
        return False


@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.close()
    sql_logger.debug("SQLite pragma настроены: foreign_keys=ON, journal_mode=WAL")
