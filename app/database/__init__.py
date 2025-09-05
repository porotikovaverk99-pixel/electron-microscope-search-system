"""
Модуль работы с базой данных

Экспортирует:
- Base - базовую модель SQLAlchemy
- engine - движок базы данных
- get_db - генератор сессий
- Все модели (User, Post и т.д.)
"""

from .session import Base, engine, get_db, init_db, health_check
from .models import Images
from app.utils.logger import logger, sql_logger
import os

__all__ = [
    'Base',
    'engine',
    'get_db',
    'init_db',
    'health_check'
]

# Конфигурация при первом импорте
_DB_INITIALIZED = False


def _initialize():
    global _DB_INITIALIZED
    if not _DB_INITIALIZED:
        try:
            sql_logger.info("Инициализация модуля database", extra={"stage": "start"})

            if not os.getenv("DB_SKIP_INIT"):
                init_db()
                health_check()

            _DB_INITIALIZED = True
            sql_logger.info("Модуль database успешно инициализирован",
                        extra={"stage": "complete"})
        except Exception as e:
            sql_logger.critical("Ошибка инициализации модуля database",
                            extra={"error": str(e), "stage": "failed"})
            raise

_initialize()
