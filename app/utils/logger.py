import logging
import os
import sys
from typing import Optional


class ColorFormatter(logging.Formatter):
    """Класс для настроек цветного вывода логов в консоль."""
    COLORS = {
        'DEBUG': '\033[36m',
        'INFO': '\033[32m',
        'WARNING': '\033[33m',
        'ERROR': '\033[31m',
        'CRITICAL': '\033[41m'
    }
    RESET = '\033[0m'

    def format(self, record):
        color = self.COLORS.get(record.levelname, '')
        message = super().format(record)
        return f"{color}{message}{self.RESET}"


def setup_logging(
        name: Optional[str] = None,
        level: int = logging.INFO,
        fmt: str = "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        log_file: Optional[str] = None,
) -> logging.Logger:
    """Настраивает и возвращает настроенный логгер.

    Args:
        name: Имя логгера (если None - root logger)
        level: Уровень логирования
        fmt: Формат строки лога
        log_file: Путь к файлу для записи логов

    Returns:
        Настроенный экземпляр логгера
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)

    # Удаляем существующие обработчики, чтобы избежать дублирования
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)

    # Создаем консольный обработчик
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_formatter = ColorFormatter(fmt)
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)

    # Если указан файл, добавляем простой FileHandler без ротации
    if log_file:
        # Создаем директорию если нужно
        log_dir = os.path.dirname(log_file)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir, exist_ok=True)

        # Используем простой FileHandler вместо RotatingFileHandler
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(level)
        file_formatter = logging.Formatter(fmt)
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)

    logger.propagate = False
    return logger


def setup_sqlalchemy_logging(
        log_file: str = 'sqlalchemy.log',
        level: int = logging.INFO,
) -> logging.Logger:
    """Настраивает специализированный логгер для SQLAlchemy."""
    # Создаем директорию если нужно
    log_dir = os.path.dirname(log_file)
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir, exist_ok=True)

    sqlalchemy_logger = logging.getLogger('sqlalchemy')

    # Удаляем существующие обработчики
    for handler in sqlalchemy_logger.handlers[:]:
        sqlalchemy_logger.removeHandler(handler)

    # Используем простой FileHandler без ротации
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setFormatter(
        logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    )
    sqlalchemy_logger.addHandler(file_handler)
    sqlalchemy_logger.setLevel(level)
    sqlalchemy_logger.propagate = False

    return sqlalchemy_logger


# Инициализация логгеров
sql_logger = setup_sqlalchemy_logging(
    log_file='logs/sql.log',
    level=logging.DEBUG
)

logger = setup_logging(
    log_file='logs/app.log',
    level=logging.DEBUG
)