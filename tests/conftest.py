import logging
import pytest
import tempfile
import os
from unittest.mock import MagicMock, patch


@pytest.fixture
def temp_log_file():
    with tempfile.NamedTemporaryFile(delete=False, suffix='.log') as temp_file:
        temp_path = temp_file.name
    yield temp_path
    if os.path.exists(temp_path):
        os.unlink(temp_path)


@pytest.fixture(autouse=True)
def clean_loggers():
    original_handlers = {}
    original_levels = {}
    original_propagate = {}
    loggers_to_clean = ['sqlalchemy', 'app_test', 'sqlalchemy_test']
    for logger_name in loggers_to_clean:
        logger = logging.getLogger(logger_name)
        original_handlers[logger_name] = logger.handlers[:]
        original_levels[logger_name] = logger.level
        original_propagate[logger_name] = logger.propagate
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)
    yield
    for logger_name in loggers_to_clean:
        logger = logging.getLogger(logger_name)
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)
        for handler in original_handlers[logger_name]:
            logger.addHandler(handler)
        logger.setLevel(original_levels[logger_name])
        logger.propagate = original_propagate[logger_name]


@pytest.fixture(scope="session", autouse=True)
def mock_loggers():
    mock_sql_logger = MagicMock()
    mock_std_logger = MagicMock()
    import app.utils.logger as logger_module
    import app.database.session as session_module
    original_attrs = {}
    attrs_to_check = [
        'setup_sqlalchemy_logging', 'setup_logging',
        'sql_logger', 'logger', 'std_logger'
    ]
    for attr_name in attrs_to_check:
        if hasattr(logger_module, attr_name):
            original_attrs[attr_name] = getattr(logger_module, attr_name)
    if hasattr(session_module, 'sql_logger'):
        original_attrs['session_sql_logger'] = getattr(session_module, 'sql_logger')
    if hasattr(logger_module, 'setup_sqlalchemy_logging'):
        logger_module.setup_sqlalchemy_logging = MagicMock(return_value=mock_sql_logger)
    if hasattr(logger_module, 'setup_logging'):
        logger_module.setup_logging = MagicMock(return_value=mock_std_logger)
    logger_module.sql_logger = mock_sql_logger
    logger_module.std_logger = mock_std_logger
    if hasattr(logger_module, 'logger'):
        logger_module.logger = mock_std_logger
    session_module.sql_logger = mock_sql_logger
    yield
    for attr_name, original_value in original_attrs.items():
        if attr_name == 'session_sql_logger':
            session_module.sql_logger = original_value
        else:
            setattr(logger_module, attr_name, original_value)

@pytest.fixture(autouse=True)
def reset_mocks():
    try:
        from app.utils.logger import sql_logger
        if hasattr(sql_logger, 'reset_mock'):
            sql_logger.reset_mock()
    except ImportError:
        pass


@pytest.fixture
def temp_db_path():
    with tempfile.TemporaryDirectory() as temp_dir:
        db_path = os.path.join(temp_dir, 'test.sqlite')
        yield db_path


@pytest.fixture
def db_manager(temp_db_path):
    with patch('app.database.session.SQLITE_DB_PATH', temp_db_path):
        from app.database.session import DatabaseManager
        manager = DatabaseManager()
        manager.db_path = temp_db_path
        manager.DB_DIR = os.path.dirname(temp_db_path)
        yield manager