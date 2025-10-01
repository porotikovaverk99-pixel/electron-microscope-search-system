import logging
import os
import tempfile
from utils import setup_logging

class TestSetupLogging:
    """Тесты для функции setup_logging"""
    def test_setup_logging_console_only(self):
        """Тестирование настройки логгера только для консоли"""
        logger = setup_logging('test_console', logging.DEBUG)
        assert logger.name == 'test_console'
        assert logger.level == logging.DEBUG
        assert len(logger.handlers) == 1
        assert isinstance(logger.handlers[0], logging.StreamHandler)

    def test_setup_logging_with_file(self):
        """Тестирование настройки логгера с файлом"""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as temp_file:
            temp_path = temp_file.name
        try:
            logger = setup_logging(
                'test_file',
                logging.INFO,
                log_file=temp_path
            )
            assert len(logger.handlers) == 2  # Console + file
            file_handlers = [h for h in logger.handlers
                             if isinstance(h, logging.handlers.RotatingFileHandler)]
            assert len(file_handlers) == 1
            test_message = "Test log message 123"
            logger.info(test_message)
            with open(temp_path, 'r') as f:
                content = f.read()
                assert test_message in content
        finally:
            if os.path.exists(temp_path):
                os.unlink(temp_path)

    def test_setup_logging_propagate_false(self):
        """Тестирование отключения распространения логов"""
        logger = setup_logging('test_propagate', logging.INFO)
        assert logger.propagate is False

    def test_setup_logging_remove_existing_handlers(self):
        """Тестирование удаления существующих обработчиков"""
        logger = logging.getLogger('test_existing')
        original_handler = logging.StreamHandler()
        logger.addHandler(original_handler)
        new_logger = setup_logging('test_existing', logging.INFO)
        assert len(new_logger.handlers) == 1
        assert new_logger.handlers[0] is not original_handler

    def test_setup_logging_different_levels(self):
        """Тестирование разных уровней логирования"""
        for level_name, level_value in [
            ('DEBUG', logging.DEBUG),
            ('INFO', logging.INFO),
            ('WARNING', logging.WARNING),
            ('ERROR', logging.ERROR),
            ('CRITICAL', logging.CRITICAL)
        ]:
            logger = setup_logging(f'test_{level_name.lower()}', level_value)
            assert logger.level == level_value

    def test_setup_logging_custom_format(self):
        """Тестирование кастомного формата"""
        custom_format = "%(levelname)s - %(message)s"
        logger = setup_logging('test_custom_format', logging.INFO, fmt=custom_format)
        console_handler = next(h for h in logger.handlers
                               if isinstance(h, logging.StreamHandler))
        assert console_handler.formatter._fmt == custom_format