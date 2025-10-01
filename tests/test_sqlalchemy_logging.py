import logging
import os
import tempfile
from utils import setup_sqlalchemy_logging  # замените your_module на имя вашего модуля


class TestSetupSQLAlchemyLogging:
    """Тесты для функции setup_sqlalchemy_logging"""

    def test_setup_sqlalchemy_logging_basic(self):
        """Базовое тестирование настройки SQLAlchemy логгера"""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as temp_file:
            temp_path = temp_file.name
        try:
            logger = setup_sqlalchemy_logging(
                log_file=temp_path,
                level=logging.DEBUG
            )
            assert logger.name == 'sqlalchemy'
            assert logger.level == logging.DEBUG
            assert len(logger.handlers) >= 1
            test_message = "SQLAlchemy test message"
            logger.debug(test_message)
            with open(temp_path, 'r') as f:
                content = f.read()
                assert test_message in content
        finally:
            if os.path.exists(temp_path):
                os.unlink(temp_path)

    def test_setup_sqlalchemy_logging_file_rotation(self):
        """Тестирование параметров ротации файлов"""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as temp_file:
            temp_path = temp_file.name
        try:
            max_bytes = 100
            backup_count = 2
            logger = setup_sqlalchemy_logging(
                log_file=temp_path,
                level=logging.INFO,
                max_bytes=max_bytes,
                backup_count=backup_count
            )
            rotating_handlers = [h for h in logger.handlers
                                 if isinstance(h, logging.handlers.RotatingFileHandler)]
            assert len(rotating_handlers) == 1
            handler = rotating_handlers[0]
            assert handler.maxBytes == max_bytes
            assert handler.backupCount == backup_count
        finally:
            if os.path.exists(temp_path):
                os.unlink(temp_path)

    def test_setup_sqlalchemy_logging_multiple_calls(self):
        """Тестирование многократного вызова функции"""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as temp_file:
            temp_path = temp_file.name
        try:
            logger1 = setup_sqlalchemy_logging(log_file=temp_path)
            handler_count_first = len(logger1.handlers)
            logger2 = setup_sqlalchemy_logging(log_file=temp_path)
            assert logger1 is logger2
            assert len(logger2.handlers) == handler_count_first
        finally:
            if os.path.exists(temp_path):
                os.unlink(temp_path)