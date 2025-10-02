import logging
import os
import sys
from typing import Optional
# from logging.handlers import RotatingFileHandler

class ColorFormatter(logging.Formatter):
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
    logger = logging.getLogger(name)
    logger.setLevel(level)

    for handler in logger.handlers[:]:
        logger.removeHandler(handler)

    # Консоль
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(ColorFormatter(fmt))
    logger.addHandler(console_handler)

    # Файл (без ротации!)
    if log_file:
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(level)
        file_handler.setFormatter(logging.Formatter(fmt))
        logger.addHandler(file_handler)

    logger.propagate = False
    return logger


def setup_sqlalchemy_logging(
        log_file: str = 'sqlalchemy.log',
        level: int = logging.INFO,
) -> logging.Logger:
    os.makedirs(os.path.dirname(log_file), exist_ok=True)

    sqlalchemy_logger = logging.getLogger('sqlalchemy')
    for handler in sqlalchemy_logger.handlers[:]:
        sqlalchemy_logger.removeHandler(handler)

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
    log_file='..app/logs/sql.log',
    level=logging.DEBUG
)

logger = setup_logging(
    log_file='..app/logs/app.log',
    level=logging.DEBUG
)