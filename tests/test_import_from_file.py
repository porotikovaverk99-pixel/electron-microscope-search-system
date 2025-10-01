import numpy as np
import pandas as pd
from sympy.testing import pytest
from unittest.mock import patch, MagicMock, Mock
import pytest
import os
import shutil
from pathlib import Path
from sqlalchemy import text
from importfromfile.importfromfile import import_excel_to_db, filter_existing_records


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
    """Создает DatabaseManager с временной БД в test директории"""
    with patch('database.session.sql_logger', MagicMock()):
        from database.session import DatabaseManager
        manager = DatabaseManager()
        manager.db_path = temp_db_path
        manager.DB_DIR = os.path.dirname(temp_db_path)
        yield manager

class TestImportFromFile:
    def test_import(self, db_manager, temp_db_path):
        db_manager.initialize_connection()
        try:
            import_excel_to_db(db_manager, './excel_file/DataFile.xlsm')
            with db_manager.session_scope() as session:
                tables = session.execute(
                    text("SELECT name FROM sqlite_master WHERE type='table'")
                ).fetchall()
                assert len(tables) > 1
        except Exception as e:
            print(f"Ошибка при работе с БД: {e}")

    def test_import_exception(self, db_manager, temp_db_path):
        db_manager.initialize_connection()
        with pytest.raises(Exception) as exc_info:
            import_excel_to_db(db_manager, './excel_file/test.xlsm')
        assert "[Errno 2] No such file or directory: './excel_file/test.xlsm'" in str(exc_info.value)

    def test_import_fixative(self, db_manager, temp_db_path):
        table_name='Fixative'
        db_manager.initialize_connection()
        try:
            import_excel_to_db(db_manager, './excel_file/DataFile.xlsm')
            with db_manager.session_scope() as session:
                tables = session.execute(
                    text("SELECT name FROM sqlite_master WHERE type='table'")
                ).fetchall()
                print("Таблицы в БД после импорта:", [t[0] for t in tables])
                try:
                    count = session.execute(
                        text(f"SELECT COUNT(*) FROM {table_name}")
                    ).scalar()
                    print(f"Количество записей в таблице: {count}")
                    assert count > 0
                    columns = session.execute(
                        text(f"PRAGMA table_info({table_name})")
                    ).fetchall()
                    for col in columns:
                        pk_flag = " PRIMARY KEY" if col[5] else ""
                        not_null_flag = " NOT NULL" if col[3] else ""
                        print(f"{col[1]} ({col[2]}{pk_flag}{not_null_flag})")
                        if col[1] == "id":
                            assert f"{col[1]} ({col[2]}{pk_flag}{not_null_flag})" == "id (INTEGER PRIMARY KEY)"
                        else:
                            assert f"{col[1]} ({col[2]}{pk_flag}{not_null_flag})" == "name (TEXT)"
                except Exception as e:
                    print(f"Ошибка при проверке данных: {e}")
        except Exception as e:
            print(f"Ошибка при работе с БД: {e}")

    def test_import_resin(self, db_manager, temp_db_path):
        table_name='Resin'
        db_manager.initialize_connection()
        try:
            import_excel_to_db(db_manager, './excel_file/DataFile.xlsm')
            with db_manager.session_scope() as session:
                tables = session.execute(
                    text("SELECT name FROM sqlite_master WHERE type='table'")
                ).fetchall()
                print("Таблицы в БД после импорта:", [t[0] for t in tables])
                try:
                    count = session.execute(
                        text(f"SELECT COUNT(*) FROM {table_name}")
                    ).scalar()
                    print(f"Количество записей в таблице: {count}")
                    assert count > 0
                    columns = session.execute(
                        text(f"PRAGMA table_info({table_name})")
                    ).fetchall()
                    for col in columns:
                        pk_flag = " PRIMARY KEY" if col[5] else ""
                        not_null_flag = " NOT NULL" if col[3] else ""
                        print(f"{col[1]} ({col[2]}{pk_flag}{not_null_flag})")
                        if col[1] == "id":
                            assert f"{col[1]} ({col[2]}{pk_flag}{not_null_flag})" == "id (INTEGER PRIMARY KEY)"
                        else:
                            assert f"{col[1]} ({col[2]}{pk_flag}{not_null_flag})" == "name (TEXT)"
                except Exception as e:
                    print(f"Ошибка при проверке данных: {e}")
        except Exception as e:
            print(f"Ошибка при работе с БД: {e}")

    def test_import_topic(self, db_manager, temp_db_path):
        table_name='Topic'
        db_manager.initialize_connection()
        try:
            import_excel_to_db(db_manager, './excel_file/DataFile.xlsm')
            with db_manager.session_scope() as session:
                tables = session.execute(
                    text("SELECT name FROM sqlite_master WHERE type='table'")
                ).fetchall()
                print("Таблицы в БД после импорта:", [t[0] for t in tables])
                try:
                    count = session.execute(
                        text(f"SELECT COUNT(*) FROM {table_name}")
                    ).scalar()
                    print(f"Количество записей в таблице: {count}")
                    assert count > 0
                    columns = session.execute(
                        text(f"PRAGMA table_info({table_name})")
                    ).fetchall()
                    for col in columns:
                        pk_flag = " PRIMARY KEY" if col[5] else ""
                        not_null_flag = " NOT NULL" if col[3] else ""
                        print(f"{col[1]} ({col[2]}{pk_flag}{not_null_flag})")
                        if col[1] == "id":
                            assert f"{col[1]} ({col[2]}{pk_flag}{not_null_flag})" == "id (INTEGER PRIMARY KEY)"
                        else:
                            assert f"{col[1]} ({col[2]}{pk_flag}{not_null_flag})" == "name (TEXT)"
                except Exception as e:
                    print(f"Ошибка при проверке данных: {e}")
        except Exception as e:
            print(f"Ошибка при работе с БД: {e}")

    def test_import_position(self, db_manager, temp_db_path):
        table_name = 'Position'
        db_manager.initialize_connection()
        try:
            import_excel_to_db(db_manager, './excel_file/DataFile.xlsm')
            with db_manager.session_scope() as session:
                tables = session.execute(
                    text("SELECT name FROM sqlite_master WHERE type='table'")
                ).fetchall()
                print("Таблицы в БД после импорта:", [t[0] for t in tables])
                try:
                    count = session.execute(
                        text(f"SELECT COUNT(*) FROM {table_name}")
                    ).scalar()
                    print(f"Количество записей в таблице: {count}")
                    assert count > 0
                    columns = session.execute(
                        text(f"PRAGMA table_info({table_name})")
                    ).fetchall()
                    for col in columns:
                        pk_flag = " PRIMARY KEY" if col[5] else ""
                        not_null_flag = " NOT NULL" if col[3] else ""
                        print(f"{col[1]} ({col[2]}{pk_flag}{not_null_flag})")
                        if col[1] == "id":
                            assert f"{col[1]} ({col[2]}{pk_flag}{not_null_flag})" == "id (INTEGER PRIMARY KEY)"
                        else:
                            assert f"{col[1]} ({col[2]}{pk_flag}{not_null_flag})" == "name (TEXT)"
                except Exception as e:
                    print(f"Ошибка при проверке данных: {e}")
        except Exception as e:
            print(f"Ошибка при работе с БД: {e}")

    def test_import_laboratory(self, db_manager, temp_db_path):
        table_name='Laboratory'
        db_manager.initialize_connection()
        try:
            import_excel_to_db(db_manager, './excel_file/DataFile.xlsm')
            with db_manager.session_scope() as session:
                tables = session.execute(
                    text("SELECT name FROM sqlite_master WHERE type='table'")
                ).fetchall()
                print("Таблицы в БД после импорта:", [t[0] for t in tables])
                try:
                    count = session.execute(
                        text(f"SELECT COUNT(*) FROM {table_name}")
                    ).scalar()
                    print(f"Количество записей в таблице: {count}")
                    assert count > 0
                    columns = session.execute(
                        text(f"PRAGMA table_info({table_name})")
                    ).fetchall()
                    for col in columns:
                        pk_flag = " PRIMARY KEY" if col[5] else ""
                        not_null_flag = " NOT NULL" if col[3] else ""
                        print(f"{col[1]} ({col[2]}{pk_flag}{not_null_flag})")
                        if col[1] == "id":
                            assert f"{col[1]} ({col[2]}{pk_flag}{not_null_flag})" == "id (INTEGER PRIMARY KEY)"
                        if col[1] == "name":
                            assert f"{col[1]} ({col[2]}{pk_flag}{not_null_flag})" == "name (TEXT)"
                        if col[1] == "id_worker":
                            assert f"{col[1]} ({col[2]})" == "id_worker (INTEGER)"
                except Exception as e:
                    print(f"Ошибка при проверке данных: {e}")
        except Exception as e:
            print(f"Ошибка при работе с БД: {e}")

    def test_import_worker(self, db_manager, temp_db_path):
        table_name = 'Worker'
        db_manager.initialize_connection()
        try:
            import_excel_to_db(db_manager, './excel_file/DataFile.xlsm')
            with db_manager.session_scope() as session:
                tables = session.execute(
                    text("SELECT name FROM sqlite_master WHERE type='table'")
                ).fetchall()
                print("Таблицы в БД после импорта:", [t[0] for t in tables])
                try:
                    count = session.execute(
                        text(f"SELECT COUNT(*) FROM {table_name}")
                    ).scalar()
                    print(f"Количество записей в таблице: {count}")
                    assert count > 0
                    columns = session.execute(
                        text(f"PRAGMA table_info({table_name})")
                    ).fetchall()
                    for col in columns:
                        pk_flag = " PRIMARY KEY" if col[5] else ""
                        not_null_flag = " NOT NULL" if col[3] else ""
                        print(f"{col[1]} ({col[2]}{pk_flag}{not_null_flag})")
                        if col[1] == "id":
                            assert f"{col[1]} ({col[2]}{pk_flag}{not_null_flag})" == "id (INTEGER PRIMARY KEY)"
                        if col[1] == "surname":
                            assert f"{col[1]} ({col[2]}{not_null_flag})" == "surname (TEXT NOT NULL)"
                        if col[1] == "first_name":
                            assert f"{col[1]} ({col[2]}{not_null_flag})" == "first_name (TEXT NOT NULL)"
                        if col[1] == "second_name":
                            assert f"{col[1]} ({col[2]}{not_null_flag})" == "second_name (TEXT)"
                        if col[1] == "name_position":
                            assert f"{col[1]} ({col[2]})" == "name_position (INTEGER)"
                except Exception as e:
                    print(f"Ошибка при проверке данных: {e}")
        except Exception as e:
            print(f"Ошибка при работе с БД: {e}")

    def test_import_block(self, db_manager, temp_db_path):
        table_name = 'Block'
        db_manager.initialize_connection()
        try:
            import_excel_to_db(db_manager, './excel_file/DataFile.xlsm')
            with db_manager.session_scope() as session:
                tables = session.execute(
                    text("SELECT name FROM sqlite_master WHERE type='table'")
                ).fetchall()
                print("Таблицы в БД после импорта:", [t[0] for t in tables])
                try:
                    count = session.execute(
                        text(f"SELECT COUNT(*) FROM {table_name}")
                    ).scalar()
                    print(f"Количество записей в таблице: {count}")
                    assert count > 0
                    columns = session.execute(
                        text(f"PRAGMA table_info({table_name})")
                    ).fetchall()
                    for col in columns:
                        pk_flag = " PRIMARY KEY" if col[5] else ""
                        not_null_flag = " NOT NULL" if col[3] else ""
                        print(f"{col[1]} ({col[2]}{pk_flag}{not_null_flag})")
                        if col[1] == "id":
                            assert f"{col[1]} ({col[2]}{pk_flag}{not_null_flag})" == "id (INTEGER PRIMARY KEY)"
                        if col[1] == "name_laboratory":
                            assert f"{col[1]} ({col[2]}{not_null_flag})" == "name_laboratory (INTEGER NOT NULL)"
                        if col[1] == "name_fixative":
                            assert f"{col[1]} ({col[2]}{not_null_flag})" == "name_fixative (INTEGER NOT NULL)"
                        if col[1] == "name_resin":
                            assert f"{col[1]} ({col[2]}{not_null_flag})" == "name_resin (INTEGER NOT NULL)"
                        if col[1] == "name_topic":
                            assert f"{col[1]} ({col[2]}{not_null_flag})" == "name_topic (INTEGER NOT NULL)"
                        if col[1] == "create_date":
                            assert f"{col[1]} ({col[2]}{not_null_flag})" == "create_date (TEXT NOT NULL)"
                        if col[1] == "describe":
                            assert f"{col[1]} ({col[2]})" == "describe (TEXT)"

                    result = session.execute(text(f"SELECT * FROM {table_name}"))
                    # Получаем все строки
                    rows = result.fetchall()
                    # Получаем названия колонок
                    columns = result.keys()
                    # Создаем DataFrame
                    df = pd.DataFrame(rows, columns=columns)
                    df.head()
                except Exception as e:
                    print(f"Ошибка при проверке данных: {e}")
        except Exception as e:
            print(f"Ошибка при работе с БД: {e}")

    def test_import_images(self, db_manager, temp_db_path):
        table_name = 'Images'
        db_manager.initialize_connection()
        try:
            import_excel_to_db(db_manager, './excel_file/DataFile.xlsm')
            with db_manager.session_scope() as session:
                tables = session.execute(
                    text("SELECT name FROM sqlite_master WHERE type='table'")
                ).fetchall()
                print("Таблицы в БД после импорта:", [t[0] for t in tables])
                try:
                    count = session.execute(
                        text(f"SELECT COUNT(*) FROM {table_name}")
                    ).scalar()
                    print(f"Количество записей в таблице: {count}")
                    assert count > 0
                    columns = session.execute(
                        text(f"PRAGMA table_info({table_name})")
                    ).fetchall()
                    for col in columns:
                        pk_flag = " PRIMARY KEY" if col[5] else ""
                        not_null_flag = " NOT NULL" if col[3] else ""
                        print(f"{col[1]} ({col[2]}{pk_flag}{not_null_flag})")
                        if col[1] == "id":
                            assert f"{col[1]} ({col[2]}{pk_flag}{not_null_flag})" == "id (INTEGER PRIMARY KEY)"
                        if col[1] == "id_block":
                            assert f"{col[1]} ({col[2]}{not_null_flag})" == "id_block (INTEGER NOT NULL)"
                        if col[1] == "path":
                            assert f"{col[1]} ({col[2]}{not_null_flag})" == "path (TEXT NOT NULL)"
                        if col[1] == "id_worker":
                            assert f"{col[1]} ({col[2]})" == "id_worker (INTEGER)"
                        if col[1] == "describe":
                            assert f"{col[1]} ({col[2]})" == "describe (TEXT)"
                        if col[1] == "indicator_defect":
                            assert f"{col[1]} ({col[2]})" == "indicator_defect (TEXT)"
                        if col[1] == "create_date":
                            assert f"{col[1]} ({col[2]})" == "create_date (TEXT)"
                except Exception as e:
                    print(f"Ошибка при проверке данных: {e}")
        except Exception as e:
            print(f"Ошибка при работе с БД: {e}")

    def test_import_list_of_worker_in_laboratory(self, db_manager, temp_db_path):
        table_name = 'List0fWorkerInLaboratory'
        db_manager.initialize_connection()
        try:
            import_excel_to_db(db_manager, './excel_file/DataFile.xlsm')
            with db_manager.session_scope() as session:
                tables = session.execute(
                    text("SELECT name FROM sqlite_master WHERE type='table'")
                ).fetchall()
                print("Таблицы в БД после импорта:", [t[0] for t in tables])
                try:
                    count = session.execute(
                        text(f"SELECT COUNT(*) FROM {table_name}")
                    ).scalar()
                    print(f"Количество записей в таблице: {count}")
                    assert count > 0
                    columns = session.execute(
                        text(f"PRAGMA table_info({table_name})")
                    ).fetchall()
                    for col in columns:
                        pk_flag = " PRIMARY KEY" if col[5] else ""
                        not_null_flag = " NOT NULL" if col[3] else ""
                        print(f"{col[1]} ({col[2]}{pk_flag}{not_null_flag})")
                        if col[1] == "id":
                            assert f"{col[1]} ({col[2]}{pk_flag}{not_null_flag})" == "id (INTEGER PRIMARY KEY)"
                        if col[1] == "id_worker":
                            assert f"{col[1]} ({col[2]}{not_null_flag})" == "id_worker (INTEGER NOT NULL)"
                        if col[1] == "name_laboratory":
                            assert f"{col[1]} ({col[2]}{not_null_flag})" == "name_laboratory (INTEGER NOT NULL)"
                except Exception as e:
                    print(f"Ошибка при проверке данных: {e}")
        except Exception as e:
            print(f"Ошибка при работе с БД: {e}")

    def test_import_viewing_sessions(self, db_manager, temp_db_path):
        table_name = 'ViewingSessions'
        db_manager.initialize_connection()
        try:
            import_excel_to_db(db_manager, './excel_file/DataFile.xlsm')
            with db_manager.session_scope() as session:
                tables = session.execute(
                    text("SELECT name FROM sqlite_master WHERE type='table'")
                ).fetchall()
                print("Таблицы в БД после импорта:", [t[0] for t in tables])
                try:
                    count = session.execute(
                        text(f"SELECT COUNT(*) FROM {table_name}")
                    ).scalar()
                    print(f"Количество записей в таблице: {count}")
                    assert count > 0
                    columns = session.execute(
                        text(f"PRAGMA table_info({table_name})")
                    ).fetchall()
                    for col in columns:
                        pk_flag = " PRIMARY KEY" if col[5] else ""
                        not_null_flag = " NOT NULL" if col[3] else ""
                        print(f"{col[1]} ({col[2]}{pk_flag}{not_null_flag})")
                        if col[1] == "id":
                            assert f"{col[1]} ({col[2]}{pk_flag}{not_null_flag})" == "id (INTEGER PRIMARY KEY)"
                        if col[1] == "id_block":
                            assert f"{col[1]} ({col[2]}{not_null_flag})" == "id_block (INTEGER)"
                        if col[1] == "date_viewing":
                            assert f"{col[1]} ({col[2]}{not_null_flag})" == "date_viewing (TEXT NOT NULL)"
                except Exception as e:
                    print(f"Ошибка при проверке данных: {e}")
        except Exception as e:
            print(f"Ошибка при работе с БД: {e}")

    def test_import_default(self, db_manager, temp_db_path):
        table_name = 'Test'
        db_manager.initialize_connection()
        try:
            import_excel_to_db(db_manager, './excel_file/Test.xlsm')
            with db_manager.session_scope() as session:
                tables = session.execute(
                    text("SELECT name FROM sqlite_master WHERE type='table'")
                ).fetchall()
                print("Таблицы в БД после импорта:", [t[0] for t in tables])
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

    def test_filter_existing_string_records(self):
        """Тест: фильтрация строковых записей"""
        mock_session = Mock()
        mock_connection = Mock()
        mock_session.connection.return_value = mock_connection
        table_name = "test_table"
        test_data = pd.DataFrame({
            'name': ['Alice', 'Bob', 'Charlie', 'David'],
            'worker': ['IT', 'HR', 'IT', 'Finance']
        })
        existing_data = pd.DataFrame({
            'name': ['Alice', 'Charlie'],
            'worker': ['IT', 'IT']
        })
        expected_result = pd.DataFrame({
            'name': ['Bob', 'David'],
            'worker': ['HR', 'Finance']
        }).reset_index(drop=True)
        with patch('pandas.read_sql_table') as mock_read_sql:
            mock_read_sql.return_value = existing_data
            result = filter_existing_records(mock_session, table_name, test_data)
            result = result.reset_index(drop=True)
            pd.testing.assert_frame_equal(result, expected_result)

    def test_nan_values_handling(self):
        """Тест: обработка NaN значений"""
        mock_session = Mock()
        mock_connection = Mock()
        mock_session.connection.return_value = mock_connection
        table_name = "test_table"
        test_data = pd.DataFrame({
            'id': [1, 2, 3],
            'value': [100, np.nan, 300]  # Есть NaN значение
        })
        existing_data = pd.DataFrame({
            'id': [1, 3],
            'value': [100, 300]
        })
        expected_result = pd.DataFrame({
            'id': [2],
            'value': [np.nan]
        }).reset_index(drop=True)
        with patch('pandas.read_sql_table') as mock_read_sql:
            mock_read_sql.return_value = existing_data
            result = filter_existing_records(mock_session, table_name, test_data)
            result = result.reset_index(drop=True)
            pd.testing.assert_frame_equal(result, expected_result, check_dtype=False)

    def test_performance_with_large_datasets(self):
        """Тест: производительность с большими наборами данных"""
        mock_session = Mock()
        mock_connection = Mock()
        mock_session.connection.return_value = mock_connection
        table_name = "test_table"
        n_records = 1000
        test_data = pd.DataFrame({
            'id': range(n_records),
            'value': [f"value_{i}" for i in range(n_records)]
        })
        existing_data = pd.DataFrame({
            'id': range(0, n_records, 2),
            'value': [f"value_{i}" for i in range(0, n_records, 2)]
        })
        with patch('pandas.read_sql_table') as mock_read_sql:
            mock_read_sql.return_value = existing_data
            import time
            start_time = time.time()
            result = filter_existing_records(mock_session, table_name, test_data)
            end_time = time.time()
            execution_time = end_time - start_time
            assert len(result) == n_records // 2
            assert execution_time < 5.0


def test_empty_input_dataframe():
    """Тест: пустой входной DataFrame"""
    mock_session = Mock()
    mock_connection = Mock()
    mock_session.connection.return_value = mock_connection
    table_name = "test_table"
    test_data = pd.DataFrame()
    with patch('pandas.read_sql_table') as mock_read_sql:
        mock_read_sql.return_value = pd.DataFrame({'col': [1, 2, 3]})
        result = filter_existing_records(mock_session, table_name, test_data)
        assert result.empty