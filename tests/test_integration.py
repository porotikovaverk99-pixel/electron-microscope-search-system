import logging
import os
import tempfile
from utils import setup_logging, setup_sqlalchemy_logging  # замените your_module


class TestIntegration:
    """Интеграционные тесты"""
    def test_multiple_loggers_coexist(self):
        """Тестирование совместной работы нескольких логгеров"""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as temp_app, \
                tempfile.NamedTemporaryFile(delete=False, suffix='.log') as temp_sql:
            app_path = temp_app.name
            sql_path = temp_sql.name
        try:
            app_logger = setup_logging('test_app', log_file=app_path)
            sql_logger = setup_sqlalchemy_logging(log_file=sql_path)
            app_message = "App test message"
            sql_message = "SQL test message"
            app_logger.info(app_message)
            sql_logger.info(sql_message)
            with open(app_path, 'r') as f:
                app_content = f.read()
                assert app_message in app_content
                assert sql_message not in app_content
            with open(sql_path, 'r') as f:
                sql_content = f.read()
                assert sql_message in sql_content
                assert app_message not in sql_content
        finally:
            for path in [app_path, sql_path]:
                if os.path.exists(path):
                    os.unlink(path)

    def test_logging_levels_respected(self):
        """Тестирование соблюдения уровней логирования"""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as temp_file:
            temp_path = temp_file.name

        try:
            logger = setup_logging('test_levels', logging.WARNING, log_file=temp_path)
            logger.debug("Debug message")
            logger.info("Info message")
            logger.warning("Warning message")
            logger.error("Error message")
            with open(temp_path, 'r') as f:
                content = f.read()
                assert "Debug message" not in content
                assert "Info message" not in content
                assert "Warning message" in content
                assert "Error message" in content
        finally:
            if os.path.exists(temp_path):
                os.unlink(temp_path)