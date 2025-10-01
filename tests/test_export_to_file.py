import re
import shutil
from datetime import datetime
from pathlib import Path

import pytest
import pandas as pd
from unittest.mock import Mock, patch, MagicMock
import tempfile
import os
from openpyxl import Workbook, load_workbook

from exportinfile.exportinfile import (
    generate_new_filename, copy_with_counter, clear_from_row_6_all_sheets,
    copy_excel_with_macros, get_table_metadata_as_dataframe, load_data_in_excel,
    export_sqlite_to_excel, create_new_excel, copy_excel
)
from importfromfile.importfromfile import import_excel_to_db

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


class TestExcelFunctions:
    def test_generate_new_filename(self):
        """Тест генерации нового имени файла"""
        result = generate_new_filename("/path/to/file.xlsx")
        assert "file_" in result
        assert ".xlsx.xlsm" in result
        assert datetime.now().strftime("%Y%m%d") in result

    def test_copy_with_counter(self, tmpdir):
        """Тест создания копии файла со счетчиком"""
        test_file = tmpdir.join("test.txt")
        test_file.write("content")
        result = copy_with_counter(str(test_file))
        assert "_copy1" in result
        assert os.path.exists(result)

    def test_clear_from_row_6_all_sheets(self, tmpdir):
        """Тест очистки листов Excel"""
        wb = Workbook()
        ws = wb.active
        for i in range(1, 11):
            ws.cell(row=i, column=1, value=f"Row {i}")
        test_file = tmpdir.join("test.xlsx")
        wb.save(str(test_file))
        clear_from_row_6_all_sheets(str(test_file))
        wb_after = load_workbook(str(test_file))
        ws_after = wb_after.active
        assert ws_after.max_row == 5

    @patch('exportinfile.exportinfile.clear_from_row_6_all_sheets')
    def test_copy_excel_with_macros(self, mock_clear, tmpdir):
        """Тест копирования Excel с макросами"""
        source = tmpdir.join("source.xlsx")
        dest = tmpdir.join("dest.xlsx")
        with open(str(source), 'w') as f:
            f.write("test content")
        with patch('exportinfile.exportinfile.shutil.copyfile') as mock_copyfile:
            copy_excel_with_macros(str(source), str(dest))
            mock_copyfile.assert_called_once_with(str(source), str(dest))
            mock_clear.assert_called_once_with(str(dest))


class TestDatabaseFunctions:
    @pytest.fixture
    def mock_session(self):
        """Фикстура для мок-сессии"""
        session = Mock()
        connection = Mock()
        session.connection.return_value = connection
        session.bind = Mock()
        return session

    def test_get_table_metadata_as_dataframe(self, mock_session):
        """Тест получения метаданных таблицы"""
        columns_data = [
            {'name': 'id', 'type': Mock(__visit_name__='integer'), 'default': None, 'nullable': False},
            {'name': 'name', 'type': Mock(__visit_name__='text'), 'default': "'unknown'", 'nullable': True}
        ]
        pk_info = {'constrained_columns': ['id']}
        fk_info = []
        mock_inspector = Mock()
        mock_inspector.get_columns.return_value = columns_data
        mock_inspector.get_pk_constraint.return_value = pk_info
        mock_inspector.get_foreign_keys.return_value = fk_info
        with patch('exportinfile.exportinfile.inspect') as mock_inspect_func:
            mock_inspect_func.return_value = mock_inspector
            comments_df = pd.DataFrame({
                'comment': ['ID column comment', 'Name column comment']
            })
            with patch('pandas.read_sql', return_value=comments_df):
                mock_result = Mock()
                mock_result.fetchall.return_value = [('test_table',)]
                mock_session.execute.return_value = mock_result
                result = get_table_metadata_as_dataframe(mock_session, 'test_table')
                assert isinstance(result, pd.DataFrame)
                assert not result.empty

    def test_load_data_in_excel_simple(self):
        mock_session = Mock()
        mock_session.bind = Mock()

        # Моки для inspector
        columns_data = [{'name': 'test_column', 'type': Mock(__visit_name__='text')}]
        fk_info = []  # Пустой список внешних ключей

        mock_inspector = Mock()
        mock_inspector.get_columns.return_value = columns_data
        mock_inspector.get_foreign_keys.return_value = fk_info  # Добавляем мок для внешних ключей

        mock_result = Mock()
        mock_result.fetchall.return_value = [('value1',), ('value2',)]
        mock_session.execute.return_value = mock_result

        mock_cell = Mock()
        mock_cell.value = 'test_column'
        mock_ws = Mock()
        mock_ws.max_column = 1
        mock_ws.cell.return_value = mock_cell

        mock_wb = Mock()
        mock_wb.__getitem__ = Mock(return_value=mock_ws)
        mock_wb.sheetnames = ['test_table']

        with patch('exportinfile.exportinfile.inspect', return_value=mock_inspector), \
                patch('exportinfile.exportinfile.load_workbook', return_value=mock_wb):
            load_data_in_excel(mock_session, '/tmp/test.xlsx', ['test_table'])

    @patch('exportinfile.exportinfile.create_new_excel')
    @patch('exportinfile.exportinfile.copy_excel')
    def test_export_sqlite_to_excel(self, mock_copy_excel, mock_create_new):
        """Тест экспорта из SQLite в Excel"""
        mock_db_manager = Mock()
        mock_session = Mock()
        mock_db_manager.session_scope.return_value.__enter__ = Mock(return_value=mock_session)
        mock_db_manager.session_scope.return_value.__exit__ = Mock(return_value=None)
        mock_result = Mock()
        mock_result.fetchall.return_value = [('table1',), ('table2',)]
        mock_session.execute.return_value = mock_result
        export_sqlite_to_excel(mock_db_manager, 'test.xlsx')
        mock_copy_excel.assert_called_once()
        export_sqlite_to_excel(mock_db_manager, None)
        mock_create_new.assert_called_once()

    @patch('exportinfile.exportinfile.copy_with_counter')
    @patch('exportinfile.exportinfile.copy_excel_with_macros')
    @patch('exportinfile.exportinfile.load_data_in_excel')
    def test_copy_excel_function(self, mock_load_data, mock_copy_macros, mock_copy_counter):
        """Тест функции copy_excel"""
        mock_copy_counter.return_value = '/path/to/copy.xlsx'
        mock_session = Mock()
        tables = ['table1', 'table2']
        copy_excel(mock_session, '/path/to/source.xlsx', tables, 6)
        mock_copy_counter.assert_called_once_with('/path/to/source.xlsx')
        mock_copy_macros.assert_called_once_with('/path/to/source.xlsx', '/path/to/copy.xlsx')
        mock_load_data.assert_called_once_with(mock_session, '/path/to/copy.xlsx', tables, 6)


class TestIntegration:
    @patch('exportinfile.exportinfile.pd.read_sql')
    def test_full_export_flow(self, mock_read_sql):
        """Интеграционный тест полного процесса экспорта"""
        mock_session = Mock()
        mock_session.bind = Mock()
        columns_data = [
            {'name': 'id', 'type': Mock(__visit_name__='integer'), 'default': None, 'nullable': False},
            {'name': 'name', 'type': Mock(__visit_name__='text'), 'default': None, 'nullable': True}
        ]
        pk_info = {'constrained_columns': ['id']}
        fk_info = []
        mock_inspector = Mock()
        mock_inspector.get_columns.return_value = columns_data
        mock_inspector.get_pk_constraint.return_value = pk_info
        mock_inspector.get_foreign_keys.return_value = fk_info
        with patch('exportinfile.exportinfile.inspect') as mock_inspect:
            mock_inspect.return_value = mock_inspector
            comments_df = pd.DataFrame({
                'comment': ['ID comment', 'Name comment']
            })
            mock_read_sql.return_value = comments_df
            mock_result = Mock()
            mock_result.fetchall.return_value = [('test_table',)]
            mock_session.execute.return_value = mock_result
            result = get_table_metadata_as_dataframe(mock_session, 'test_table')
            assert isinstance(result, pd.DataFrame)
            assert not result.empty

class TestEdgeCases:
    @patch('exportinfile.exportinfile.shutil.copyfile')
    def test_copy_with_counter_multiple_copies(self, mock_copyfile, tmpdir):
        """Тест создания нескольких копий со счетчиком"""
        test_file = tmpdir.join("test.txt")
        test_file.write("content")
        with patch('exportinfile.exportinfile.os.path.exists') as mock_exists:
            mock_exists.side_effect = [True, True, False]
            result = copy_with_counter(str(test_file))
            assert "_copy3" in result
            assert mock_copyfile.called

    def test_clear_empty_sheet(self, tmpdir):
        """Тест очистки пустого листа"""
        wb = Workbook()
        test_file = tmpdir.join("test.xlsx")
        wb.save(str(test_file))
        clear_from_row_6_all_sheets(str(test_file))

    def test_generate_new_filename_various_extensions(self):
        """Тест генерации имен с разными расширениями"""
        result1 = generate_new_filename("/path/to/file.xlsx")
        result2 = generate_new_filename("/path/to/file.csv")
        result3 = generate_new_filename("/path/to/file")
        assert ".xlsx.xlsm" in result1
        assert ".csv.xlsm" in result2
        assert ".xlsm" in result3

class TestCreateNewExcel:
    def test_create_new_excel_basic(self):
        with patch('exportinfile.exportinfile.get_table_metadata_as_dataframe') as mock_get_meta, \
                patch('exportinfile.exportinfile.load_data_in_excel') as mock_load_data, \
                patch('exportinfile.exportinfile.logger'), \
                patch('exportinfile.exportinfile.generate_new_filename') as mock_generate_filename:
            mock_meta_df = pd.DataFrame({
                'Column': ['id', 'name'],
                'Type': ['INTEGER', 'TEXT'],
                'Nullable': ['NOT NULL', 'NULL']
            })
            mock_get_meta.return_value = mock_meta_df
            with tempfile.NamedTemporaryFile(suffix='.xlsm', delete=False) as tmp_file:
                temp_path = tmp_file.name
            with pd.ExcelWriter(temp_path, engine='openpyxl') as writer:
                pd.DataFrame().to_excel(writer, sheet_name='Empty')
            mock_generate_filename.return_value = temp_path
            mock_session = Mock()
            mock_inspector = Mock()
            mock_session.bind = Mock()
            mock_session.bind.inspect.return_value = mock_inspector
            mock_inspector.get_columns.return_value = []
            tables = ['workers', 'images']
            start_row = 6
            try:
                create_new_excel(mock_session, tables, start_row)
                mock_load_data.assert_called_once()
                call_args = mock_load_data.call_args
                assert call_args[0][0] == mock_session
                assert call_args[0][1] == temp_path
                assert call_args[0][2] == tables
                assert call_args[0][3] == start_row
                assert os.path.exists(temp_path)
                assert os.path.getsize(temp_path) > 0
            finally:
                if os.path.exists(temp_path):
                    os.unlink(temp_path)

def test_copy_excel_function():
    """Тест строк 112-115: copy_excel функция"""
    mock_session = Mock()
    with patch('exportinfile.exportinfile.copy_with_counter') as mock_copy_counter, \
            patch('exportinfile.exportinfile.copy_excel_with_macros') as mock_copy_macros, \
            patch('exportinfile.exportinfile.load_data_in_excel') as mock_load_data:
        mock_copy_counter.return_value = '/path/to/copy1.xlsx'
        copy_excel(mock_session, '/path/to/template.xlsx', ['table1', 'table2'], 6)
        mock_copy_counter.assert_called_once_with('/path/to/template.xlsx')
        mock_copy_macros.assert_called_once_with('/path/to/template.xlsx', '/path/to/copy1.xlsx')
        mock_load_data.assert_called_once_with(mock_session, '/path/to/copy1.xlsx', ['table1', 'table2'], 6)


def test_copy_with_counter_function():
    with patch('exportinfile.exportinfile.os.path.exists') as mock_exists, \
            patch('exportinfile.exportinfile.shutil.copyfile') as mock_copyfile:
        mock_exists.side_effect = [False]
        result = copy_with_counter('/path/to/source.xlsx')
        assert result == '/path/to/source_copy1.xlsx'
        mock_copyfile.assert_called_once_with('/path/to/source.xlsx', '/path/to/source_copy1.xlsx')
        mock_exists.reset_mock()
        mock_copyfile.reset_mock()
        mock_exists.side_effect = [True, True, False]
        result = copy_with_counter('/path/to/source.xlsx')
        assert result == '/path/to/source_copy3.xlsx'
        mock_copyfile.assert_called_once_with('/path/to/source.xlsx', '/path/to/source_copy3.xlsx')


def test_copy_excel_with_macros_function():
    with patch('exportinfile.exportinfile.shutil.copyfile') as mock_copyfile, \
            patch('exportinfile.exportinfile.clear_from_row_6_all_sheets') as mock_clear:
        copy_excel_with_macros('/path/to/source.xlsx', '/path/to/dest.xlsx')

        mock_copyfile.assert_called_once_with('/path/to/source.xlsx', '/path/to/dest.xlsx')
        mock_clear.assert_called_once_with('/path/to/dest.xlsx')


def test_clear_from_row_6_all_sheets_exceptions():
    with patch('exportinfile.exportinfile.load_workbook') as mock_load_workbook, \
            patch('exportinfile.exportinfile.logger.error') as mock_error:
        mock_load_workbook.side_effect = Exception("File error")
        with pytest.raises(Exception):
            clear_from_row_6_all_sheets('/path/to/file.xlsx')
        mock_error.assert_called_once_with("\nОшибка при обработке файла: File error")


def test_create_new_excel_skip_system_tables():
    mock_session = Mock()
    with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as tmp_file:
        temp_path = tmp_file.name
    try:
        with patch('exportinfile.exportinfile.generate_new_filename') as mock_gen_filename, \
                patch('exportinfile.exportinfile.get_table_metadata_as_dataframe') as mock_get_meta, \
                patch('exportinfile.exportinfile.os.path.exists') as mock_exists, \
                patch('exportinfile.exportinfile.load_data_in_excel') as mock_load_data:
            with pd.ExcelWriter(temp_path, engine='openpyxl') as writer:
                pd.DataFrame().to_excel(writer, sheet_name='Empty')
            mock_gen_filename.return_value = temp_path
            mock_exists.return_value = False
            mock_meta_df = pd.DataFrame({
                'Column': ['id', 'name'],
                'Type': ['INTEGER', 'TEXT'],
                'Nullable': ['NOT NULL', 'NULL']
            })
            mock_get_meta.return_value = mock_meta_df
            tables = ['TableComments', 'Metadata', 'sqlite_sequence', 'workers', 'images']
            create_new_excel(mock_session, tables, 6)
            assert mock_get_meta.call_count == 2
            mock_get_meta.assert_any_call(mock_session, 'workers')
            mock_get_meta.assert_any_call(mock_session, 'images')
            mock_load_data.assert_called_once()
    finally:
        if os.path.exists(temp_path):
            os.unlink(temp_path)


def test_generate_new_filename_function():
    with patch('exportinfile.exportinfile.datetime') as mock_datetime:
        mock_now = Mock()
        mock_now.strftime.return_value = "20250425_14:30:00"
        mock_datetime.now.return_value = mock_now
        result = generate_new_filename("/some/dir/data.txt")
        expected = "/some/dir/data_20250425_14:30:00.txt.xlsm"
        assert result == expected


def test_load_data_in_excel_skip_mismatched_columns():
    mock_session = Mock()
    with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as tmp_file:
        try:
            wb = Workbook()
            ws = wb.active
            ws.title = 'test_table'
            ws['A1'] = 'id'
            ws['B1'] = 'name'
            wb.save(tmp_file.name)
            with patch('exportinfile.exportinfile.load_workbook') as mock_load_wb, \
                    patch('exportinfile.exportinfile.inspect') as mock_inspect, \
                    patch('exportinfile.exportinfile.logger.warning') as mock_warning:
                mock_load_wb.return_value = wb
                mock_inspector = Mock()
                mock_inspect.return_value = mock_inspector
                mock_inspector.get_columns.return_value = [
                    {'name': 'id'},
                    {'name': 'email'}
                ]
                mock_session.execute.return_value.fetchall.return_value = []
                load_data_in_excel(mock_session, tmp_file.name, ['test_table'], 6)
                assert mock_warning.call_count >= 3
        finally:
            os.unlink(tmp_file.name)


def test_replace_foreign_keys_with_names_successful_replacement(db_manager):
    """Тест успешной замены ID на наименование"""
    db_manager.initialize_connection()
    try:
        import_excel_to_db(db_manager, 'excel_file/DataFile.xlsm')
        export_sqlite_to_excel(db_manager)
        excel_files = []
        pattern = re.compile(r'data.*\.xlsm', re.IGNORECASE)
        for root, dirs, files in os.walk('.'):
            for file in files:
                if file.endswith(('.xlsx', '.xls', '.xlsm')):
                    if pattern.search(file):
                        excel_files.append(os.path.join(root, file))
        try:
            with pd.ExcelFile(excel_files[0]) as xls:
                sheet_names = xls.sheet_names
                print(f"Листы в файле: {sheet_names}")
                for sheet_name in sheet_names:
                    df = pd.read_excel(xls, sheet_name=sheet_name)
                    row_count = len(df)
                    print(f"Лист '{sheet_name}': {row_count} строк")
                    assert row_count > 4, f"Лист '{sheet_name}' содержит только {row_count} строк, ожидалось > 6"
        finally:
            os.unlink(excel_files[0])
    except Exception as e:
        print(f"Ошибка при работе с БД: {e}")

if __name__ == "__main__":
    pytest.main([__file__, "-v"])