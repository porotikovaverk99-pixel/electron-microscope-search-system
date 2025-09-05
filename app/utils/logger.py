import logging
import sys
from typing import Optional
from logging.handlers import RotatingFileHandler


class ColorFormatter(logging.Formatter):
    COLORS = {
        'DEBUG': '\033[36m',  # Cyan
        'INFO': '\033[32m',  # Green
        'WARNING': '\033[33m',  # Yellow
        'ERROR': '\033[31m',  # Red
        'CRITICAL': '\033[41m'  # Red background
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
        max_bytes: int = 1024 * 1024,  # 1 MB
        backup_count: int = 5
) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(level)
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_formatter = ColorFormatter(fmt)
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    if log_file:
        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=max_bytes,
            backupCount=backup_count,
            delay=False
        )
        file_handler.setLevel(level)
        file_formatter = logging.Formatter(fmt)
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)
    logger.propagate = False
    return logger


def setup_sqlalchemy_logging(
        log_file: str = 'sqlalchemy.log',
        level: int = logging.INFO,
        max_bytes: int = 1024 * 1024,
        backup_count: int = 5
):
    handler = RotatingFileHandler(
        log_file,
        maxBytes=max_bytes,
        backupCount=backup_count
    )
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    sqlalchemy_logger = logging.getLogger('sqlalchemy')
    sqlalchemy_logger.addHandler(handler)
    sqlalchemy_logger.setLevel(level)
    return sqlalchemy_logger

sql_logger = setup_sqlalchemy_logging(
    log_file='logs/sql.log',
    level=logging.DEBUG
)

logger = setup_logging(
    log_file='logs/app.log',
    level=logging.DEBUG
)

__all__ = ['logger', 'sql_logger']