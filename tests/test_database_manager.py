from unittest.mock import patch, MagicMock
import pytest
import os
import shutil
from pathlib import Path
from sqlalchemy import Column, Integer, String, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm.session import Session
from database import Base, DatabaseManager

class ExampleModel(Base):
    __tablename__ = 'test_table'
    id = Column(Integer, primary_key=True)
    name = Column(String(50))

    def __init__(self, name=None):
        self.name = name

@pytest.fixture
def test_temp_dir():
    """Создает временную директорию внутри папки test """
    test_dir = Path(__file__).parent
    temp_dir = test_dir / "temp_test_data"
    temp_dir.mkdir(exist_ok=True)
    yield temp_dir
    if temp_dir.exists():
        shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.fixture
def temp_db_path(test_temp_dir):
    """Создает временный путь к БД внутри test директории """
    db_path = test_temp_dir / "test_db.sqlite"
    yield str(db_path)
    if db_path.exists():
        db_path.unlink()


@pytest.fixture
def db_manager(temp_db_path):
    """Создает DatabaseManager с временной БД в test директории """
    with patch('database.session.sql_logger', MagicMock()):
        from database.session import DatabaseManager

        manager = DatabaseManager()
        manager.db_path = temp_db_path
        manager.DB_DIR = os.path.dirname(temp_db_path)
        yield manager


@pytest.fixture
def mock_sql_logger():
    """Мокает sql_logger."""
    with patch('database.session.sql_logger') as mock_logger:
        yield mock_logger


class TestDatabaseManager:
    """Тесты для DatabaseManager"""
    def test_initialization(self, db_manager, temp_db_path):
        """Тест инициализации менеджера"""
        assert db_manager.db_path == temp_db_path
        assert db_manager.engine is None
        assert db_manager.Session is None
        assert db_manager.DB_DIR == os.path.dirname(temp_db_path)
        assert db_manager.bind is None

    def test_initialize_connection_success(self, db_manager, temp_db_path, mock_sql_logger):
        """Тест успешного подключения к БД"""
        result = db_manager.initialize_connection()
        assert result is True
        assert db_manager.engine is not None
        assert db_manager.Session is not None
        assert db_manager.bind == db_manager.engine
        assert os.path.exists(db_manager.DB_DIR)
        mock_sql_logger.critical.assert_not_called()

    def test_initialize_connection_directory_creation_error(self, db_manager, mock_sql_logger):
        """Тест ошибки создания директории"""
        with patch('os.makedirs', side_effect=OSError("Permission denied")):
            with pytest.raises(OSError):
                db_manager.initialize_connection()
        assert mock_sql_logger.critical.called

    def test_initialize_connection_engine_error(self, db_manager, mock_sql_logger):
        """Тест ошибки создания движка"""
        with patch('database.session.create_engine', side_effect=SQLAlchemyError("Engine error")):
            with pytest.raises(SQLAlchemyError):
                db_manager.initialize_connection()
        assert mock_sql_logger.critical.called

    def test_initialize_database_success(self, db_manager, temp_db_path, mock_sql_logger):
        """Тест успешного создания структуры БД"""
        db_manager.initialize_connection()
        result = db_manager.initialize_database()
        assert result is True
        assert os.path.exists(temp_db_path)
        assert os.path.getsize(temp_db_path) > 0
        assert mock_sql_logger.info.called

    def test_initialize_database_error(self, db_manager, mock_sql_logger):
        """Тест ошибки создания структуры БД"""
        db_manager.initialize_connection()
        with patch.object(Base.metadata, 'create_all', side_effect=SQLAlchemyError("Create error")):
            with pytest.raises(SQLAlchemyError):
                db_manager.initialize_database()
        assert mock_sql_logger.critical.called

    def test_session_scope_success(self, db_manager):
        """Тест успешной работы с сессией"""
        db_manager.initialize_connection()
        db_manager.initialize_database()
        with db_manager.session_scope() as session:
            assert session is not None
            assert session.is_active
            result = session.execute(text("SELECT 1")).scalar()
            assert result == 1

    def test_session_scope_rollback_on_error(self, db_manager, mock_sql_logger):
        """Тест отката транзакции при ошибке"""
        db_manager.initialize_connection()
        db_manager.initialize_database()
        with pytest.raises(ValueError):
            with db_manager.session_scope() as session:
                raise ValueError("Test error")
        assert mock_sql_logger.error.called

    def test_session_scope_behavior(self, db_manager):
        """Тест поведения сессии после контекста"""
        db_manager.initialize_connection()
        db_manager.initialize_database()
        session_obj = None
        try:
            with db_manager.session_scope() as session:
                session_obj = session
                session.execute(text("""
                    CREATE TABLE IF NOT EXISTS test_table (
                        id INTEGER PRIMARY KEY,
                        name TEXT
                    )
                """))
                session.execute(text("INSERT INTO test_table (name) VALUES ('test')"))
                raise ValueError("Test error")
        except ValueError:
            pass
        with db_manager.session_scope() as session:
            result = session.execute(text("SELECT COUNT(*) FROM test_table")).scalar()
            assert result == 0
        result = session_obj.execute(text("SELECT 1")).scalar()
        assert result == 1

    def test_session_scope_transaction(self, db_manager):
        """Тест состояния транзакции после контекста"""
        db_manager.initialize_connection()
        db_manager.initialize_database()
        session_obj = None
        try:
            with db_manager.session_scope() as session:
                session_obj = session
                raise ValueError("Test error")
        except ValueError:
            pass
        assert session_obj.is_active

    def test_session_close_called(self, db_manager):
        """Тест на session.close()"""
        db_manager.initialize_connection()
        with patch.object(Session, 'close') as mock_close:
            try:
                with db_manager.session_scope():
                    raise ValueError("Test error")
            except ValueError:
                pass
            assert mock_close.called

    def test_health_check_success(self, db_manager):
        """Тест успешной проверки здоровья БД"""
        db_manager.initialize_connection()
        db_manager.initialize_database()
        result = db_manager.health_check()
        assert result is True

    def test_health_check_failure(self, db_manager):
        """Тест неудачной проверки здоровья БД"""
        db_manager.initialize_connection()
        db_manager.initialize_database()
        with patch.object(db_manager.engine, 'connect') as mock_connect:
            mock_connect.side_effect = Exception("Connection failed")
            result = db_manager.health_check()
            assert result is False

    def test_health_check_no_engine(self, db_manager):
        """Тест проверки здоровья без инициализации движка"""
        result = db_manager.health_check()
        assert result is False

    def test_get_db_size(self, db_manager, temp_db_path):
        """Тест получения размера БД"""
        db_manager.initialize_connection()
        db_manager.initialize_database()
        size = db_manager._get_db_size()
        assert size > 0
        assert isinstance(size, int)

    def test_get_db_size_nonexistent(self, db_manager):
        """Тест получения размера несуществующей БД"""
        size = db_manager._get_db_size()
        assert size == 0

    def test_error_context_creation(self, db_manager):
        """Тест создания контекста ошибки"""
        error = ValueError("Test error")
        context = db_manager._create_error_context(error)
        assert context["error"] == "Test error"
        assert context["error_type"] == "ValueError"
        assert context["db_path"] == db_manager.db_path
        assert "timestamp" in context

    def test_success_context_creation(self, db_manager):
        """Тест создания контекста успеха"""
        context = db_manager._create_success_context(1.2345)
        assert context["duration"] == 1.234
        assert context["db_path"] == db_manager.db_path
        assert "timestamp" in context

    def test_multiple_initializations(self, db_manager):
        """Тест множественной инициализации"""
        result1 = db_manager.initialize_connection()
        engine1 = db_manager.engine
        result2 = db_manager.initialize_connection()
        engine2 = db_manager.engine
        assert result1 is True
        assert result2 is True
        assert engine1.url == engine2.url

    def test_database_operations_after_init(self, db_manager):
        """Тест операций с БД после инициализации"""
        db_manager.initialize_connection()
        db_manager.initialize_database()
        with db_manager.session_scope() as session:
            session.execute(
                text("INSERT INTO test_table (name) VALUES ('test')")
            )
        with db_manager.session_scope() as session:
            result = session.execute(
                text("SELECT id, name FROM test_table WHERE name = 'test'")
            ).fetchone()
            assert result is not None
            record_id, record_name = result
            assert record_name == "test"

    def test_concurrent_sessions(self, db_manager):
        db_manager.initialize_connection()
        db_manager.initialize_database()
        with db_manager.session_scope() as session1:
            session1.execute(
                text("INSERT INTO test_table (name) VALUES ('session1')")
            )
        with db_manager.session_scope() as session2:
            session2.execute(
                text("INSERT INTO test_table (name) VALUES ('session2')")
            )
        with db_manager.session_scope() as session:
            results = session.execute(
                text("SELECT name FROM test_table")
            ).fetchall()
            assert len(results) == 2
            assert results == [('session1',), ('session2',)]


class TestDatabaseManagerEdgeCases:
    """Тесты граничных случаев для DatabaseManager"""
    @pytest.fixture
    def db_manager_with_long_path(self, test_temp_dir):
        """Создает менеджер с очень длинным путем в test директории"""
        long_path = test_temp_dir / ("a" * 100 + ".sqlite")
        manager = DatabaseManager()
        manager.db_path = str(long_path)
        manager.DB_DIR = str(test_temp_dir)
        yield manager

    def test_long_db_path(self, db_manager_with_long_path, test_temp_dir):
        """Тест работы с очень длинным путем к БД в test директории"""
        result = db_manager_with_long_path.initialize_connection()
        assert result is True
        result = db_manager_with_long_path.initialize_database()
        assert result is True
        assert os.path.exists(db_manager_with_long_path.db_path)
        assert str(test_temp_dir) in db_manager_with_long_path.db_path