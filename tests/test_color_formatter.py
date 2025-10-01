import logging
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))
from utils import ColorFormatter

class TestColorFormatter:
    """Тесты для ColorFormatter"""
    def test_format_debug_level(self):
        """Тестирование форматирования для уровня DEBUG"""
        formatter = ColorFormatter()
        record = logging.LogRecord(
            name='test',
            level=logging.DEBUG,
            pathname='test.py',
            lineno=1,
            msg='Debug message',
            args=(),
            exc_info=None
        )
        result = formatter.format(record)
        assert 'Debug message' in result
        assert '\033[36m' in result
        assert '\033[0m' in result

    def test_format_info_level(self):
        """Тестирование форматирования для уровня INFO"""
        formatter = ColorFormatter()
        record = logging.LogRecord(
            name='test',
            level=logging.INFO,
            pathname='test.py',
            lineno=1,
            msg='Info message',
            args=(),
            exc_info=None
        )
        result = formatter.format(record)
        assert '\033[32m' in result

    def test_format_error_level(self):
        """Тестирование форматирования для уровня ERROR"""
        formatter = ColorFormatter()
        record = logging.LogRecord(
            name='test',
            level=logging.ERROR,
            pathname='test.py',
            lineno=1,
            msg='Error message',
            args=(),
            exc_info=None
        )
        result = formatter.format(record)
        assert '\033[31m' in result

    def test_format_unknown_level(self):
        """Тестирование форматирования для неизвестного уровня"""
        formatter = ColorFormatter()
        record = logging.LogRecord(
            name='test',
            level=100,
            pathname='test.py',
            lineno=1,
            msg='Unknown message',
            args=(),
            exc_info=None
        )
        result = formatter.format(record)
        assert 'Unknown message' in result
        assert result.startswith('Unknown message') or '] test:' in result