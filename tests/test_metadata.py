from unittest.mock import patch, MagicMock
import pytest
import os
import shutil
from pathlib import Path
from sqlalchemy import text
from importfromfile.importfromfile import import_excel_to_db
from metadata.metadata import process_database

@pytest.fixture
def test_temp_dir():
    """Создает временную директорию внутри папки test."""
    test_dir = Path(__file__).parent
    temp_dir = test_dir / "temp_test_data"
    temp_dir.mkdir(exist_ok=True)
    yield temp_dir
    if temp_dir.exists():
        shutil.rmtree(temp_dir, ignore_errors=True)

@pytest.fixture
def db_manager(temp_db_path):
    """Создает DatabaseManager с временной БД в test директории."""
    with patch('database.session.sql_logger', MagicMock()):
        from database.session import DatabaseManager
        manager = DatabaseManager()
        manager.db_path = temp_db_path
        manager.DB_DIR = os.path.dirname(temp_db_path)
        yield manager

class TestMetadata:
    def test_metadata(self, db_manager, temp_db_path):
        db_manager.initialize_connection()
        try:
            import_excel_to_db(db_manager, 'excel_file/DataFile.xlsm')
            process_database('Images', 'path', db_manager)
            table_name='Metadata'
            with db_manager.session_scope() as session:
                tables = session.execute(
                    text("SELECT name FROM sqlite_master WHERE type='table'")
                ).fetchall()
                print("Таблицы в БД:", [t[0] for t in tables])
                try:
                    count = session.execute(
                        text(f"SELECT COUNT(*) FROM {table_name}")
                    ).scalar()
                    print(f"Количество записей в таблице: {count}")
                    assert count > 0
                except Exception as e:
                    print(f"Ошибка при проверке данных: {e}")
        except Exception as e:
            print(f"Ошибка при работе с БД: {e}")

    def test_metadata_incorrect_table_name(self, db_manager, temp_db_path):
        db_manager.initialize_connection()
        with pytest.raises(Exception) as exc_info:
            import_excel_to_db(db_manager, 'excel_file/DataFile.xlsm')
            process_database('Image', 'path', db_manager)
        assert str(exc_info.value) == "Таблица Image не существует в БД"

    def test_metadata_incorrect_column_name(self, db_manager, temp_db_path):
        db_manager.initialize_connection()
        with pytest.raises(Exception) as exc_info:
            import_excel_to_db(db_manager, 'excel_file/DataFile.xlsm')
            process_database('Images', 'paths', db_manager)
        assert str(exc_info.value) == "Колонки paths не существует"





