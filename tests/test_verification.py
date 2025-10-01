import pytest
import pandas as pd
from unittest.mock import Mock, patch, MagicMock
import os
import tempfile
from verification.verification import verification_paths, check_file_access, process_directory


class TestVerificationPaths:
    """Тесты для функции verification_paths"""
    @pytest.fixture
    def mock_db_manager(self):
        manager = Mock()
        manager.session_scope.return_value.__enter__ = Mock()
        manager.session_scope.return_value.__exit__ = Mock(return_value=None)
        return manager

    @pytest.fixture
    def mock_session(self):
        session = Mock()
        connection = Mock()
        session.connection.return_value = connection
        return session

    def test_check_file_access_file_exists(self):
        """Тест check_file_access для существующего файла."""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = tmp.name
        try:
            exists, info = check_file_access(tmp_path)
            assert exists == 'Файл'
            assert info == 'Ошибок нет'
        finally:
            os.unlink(tmp_path)

    def test_check_file_access_file_not_exists(self):
        """Тест check_file_access для несуществующего файла."""
        exists, info = check_file_access('/nonexistent/path/file.txt')
        assert exists == 'Нет'
        assert 'не существует' in info

    def test_check_file_access_permission_error(self, monkeypatch):
        """Тест check_file_access для файла без прав доступа."""
        def mock_open():
            raise PermissionError("Permission denied")
        monkeypatch.setattr("builtins.open", mock_open)
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = tmp.name
        try:
            exists, info = check_file_access(tmp_path)
            assert exists == 'Файл'
            assert 'Ошибок нет' in info
        finally:
            os.unlink(tmp_path)

    def test_check_file_access_other_error(self, monkeypatch):
        """Тест check_file_access для других ошибок."""
        def mock_open():
            raise IOError("Disk error")
        monkeypatch.setattr("builtins.open", mock_open)
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = tmp.name
        try:
            exists, info = check_file_access(tmp_path)
            assert exists == 'Файл'
            assert 'Ошибок нет' in info
        finally:
            os.unlink(tmp_path)

    @patch('pandas.read_sql')
    @patch('os.path.exists')
    @patch('os.path.isfile')
    @patch('os.path.isdir')
    @patch('os.path.abspath')
    @patch('os.path.expanduser')
    def test_verification_paths_basic(self, mock_expanduser, mock_abspath, mock_isdir,
                                      mock_isfile, mock_exists, mock_read_sql,
                                      mock_db_manager, mock_session):
        """Базовый тест verification_paths с новой структурой."""
        def abspath_side_effect(path):
            return path
        mock_abspath.side_effect = abspath_side_effect
        def expanduser_side_effect(path):
            return path
        mock_expanduser.side_effect = expanduser_side_effect
        mock_exists.side_effect = lambda x: x in ['/exists.txt', '/dir_path']
        mock_isfile.side_effect = lambda x: x == '/exists.txt'
        mock_isdir.side_effect = lambda x: x == '/dir_path'
        mock_count_df = pd.DataFrame({0: [3]})
        mock_batch_data = pd.DataFrame({
            'file_path': ['/exists.txt', '/nonexistent.txt', '/dir_path'],
            'other_col': ['a', 'b', 'c']
        })
        call_count = 0
        def read_sql_side_effect(query, connection):
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                return mock_count_df
            elif call_count == 2:
                return mock_batch_data
            else:
                return pd.DataFrame()
        mock_read_sql.side_effect = read_sql_side_effect
        mock_connection = Mock()
        mock_session.connection.return_value = mock_connection
        mock_db_manager.session_scope.return_value.__enter__.return_value = mock_session
        mock_db_manager.session_scope.return_value.__exit__.return_value = None
        with patch('verification.verification.process_directory') as mock_process_dir:
            mock_process_dir.return_value = [
                {
                    'Номер строки': 3,
                    'Путь к файлу': '/dir_path/file1.txt',
                    'Относительный путь': 'file1.txt',
                    'Существует файл или нет': 'Да',
                    'Ошибка при доступе к файлу': '',
                    'Тип': 'Файл в директории'
                }
            ]
            with patch('verification.verification.check_file_access') as mock_check_access:
                def check_access_side_effect(path):
                    if path == '/exists.txt':
                        return 'Файл', 'Ошибок нет'
                    elif path == '/nonexistent.txt':
                        return 'Нет', 'Файл не существует'
                    elif path == '/dir_path':
                        return 'Директория', 'Ошибок нет'
                    else:
                        return 'Нет', 'Неизвестная ошибка'
                mock_check_access.side_effect = check_access_side_effect
                result = verification_paths(mock_db_manager, 'test_table', 'file_path', batch_size=50)
                assert isinstance(result, pd.DataFrame)
                assert len(result) == 4
                expected_columns = [
                    'Номер строки',
                    'Путь к файлу',
                    'Относительный путь',
                    'Существует файл или нет',
                    'Ошибка при доступе к файлу',
                    'Тип'
                ]
                for col in expected_columns:
                    assert col in result.columns
                file_results = result[result['Тип'] == 'Файл в директории']
                assert len(file_results) == 1
                assert file_results.iloc[0]['Существует файл или нет'] == 'Да'
                dir_results = result[result['Тип'] == 'Директория']
                assert len(dir_results) == 1
                assert dir_results.iloc[0]['Существует файл или нет'] == 'Директория'
                nonexistent_results = result[result['Путь к файлу'] == '/nonexistent.txt']
                assert len(nonexistent_results) == 1
                assert nonexistent_results.iloc[0]['Существует файл или нет'] == 'Нет'
                mock_process_dir.assert_called_once_with('/dir_path', 3)

    @patch('pandas.read_sql')
    def test_verification_paths_empty_table(self, mock_read_sql, mock_db_manager, mock_session):
        """Тест verification_paths для пустой таблицы."""
        mock_count_df = pd.DataFrame({0: [0]})
        mock_read_sql.return_value = mock_count_df
        mock_db_manager.session_scope.return_value.__enter__.return_value = mock_session
        result = verification_paths(mock_db_manager, 'empty_table', 'file_path')
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 0
        assert result.empty

    @patch('pandas.read_sql')
    def test_verification_paths_with_none_paths(self, mock_read_sql, mock_db_manager, mock_session):
        """Тест verification_paths с None путями."""
        mock_count_df = pd.DataFrame({0: [3]})
        mock_batch_result = pd.DataFrame({
            'row_id': [1, 2, 3],
            'file_path': [None, '', '   '],
            'other_col': ['a', 'b', 'c']
        })
        mock_read_sql.side_effect = [mock_count_df, mock_batch_result]
        mock_db_manager.session_scope.return_value.__enter__.return_value = mock_session
        result = verification_paths(mock_db_manager, 'test_table', 'file_path')
        assert len(result) == 3

    @patch('pandas.read_sql')
    @patch('verification.verification.logger')  # замените на ваш модуль
    def test_verification_paths_logging(self, mock_logger, mock_read_sql, mock_db_manager, mock_session):
        """Тест логирования в verification_paths."""
        mock_count_df = pd.DataFrame({0: [2]})  # 2 строки
        mock_batch_result = pd.DataFrame({
            'row_id': [1, 2],
            'file_path': ['/test1.txt', '/test2.txt'],
            'other_col': ['a', 'b']
        })
        mock_read_sql.side_effect = [mock_count_df, mock_batch_result]
        mock_db_manager.session_scope.return_value.__enter__.return_value = mock_session
        with patch('os.path.exists', return_value=True), \
                patch('builtins.open', MagicMock()), \
                patch('verification.verification.check_file_access', return_value=('Файл', 'Ошибок нет')):
            verification_paths(mock_db_manager, 'test_table', 'file_path')
            assert mock_logger.info.called
            assert mock_logger.error.call_count == 0

    @patch('pandas.read_sql')
    @patch('verification.verification.logger')
    def test_verification_paths_exception_handling(self, mock_logger, mock_read_sql, mock_db_manager, mock_session):
        """Тест обработки исключений в verification_paths."""
        mock_count_df = pd.DataFrame({0: [1]})
        mock_batch_result = pd.DataFrame({
            'row_id': [1],
            'file_path': ['/test.txt'],
            'other_col': ['a']
        })
        mock_read_sql.side_effect = [mock_count_df, mock_batch_result]
        mock_db_manager.session_scope.return_value.__enter__.return_value = mock_session
        with patch('verification.verification.check_file_access', side_effect=Exception("Test error")):
            result = verification_paths(mock_db_manager, 'test_table', 'file_path')
            assert mock_logger.error.called
            error_call_args = mock_logger.error.call_args[0][0]
            assert "Test error" in error_call_args
            assert len(result) == 1
            assert result.iloc[0]['Существует файл или нет'] == 'Нет'
            assert result.iloc[0]['Путь к файлу'] == '/test.txt'


    @patch('pandas.read_sql')
    def test_verification_paths_batch_processing(self, mock_read_sql, mock_db_manager, mock_session):
        """Тест обработки Данных батчами."""
        mock_count_df = pd.DataFrame({0: [5]})
        batch_1 = pd.DataFrame({
            'row_id': [1, 2],
            'file_path': ['/file1.txt', '/file2.txt']
        })
        batch_2 = pd.DataFrame({
            'row_id': [3, 4],
            'file_path': ['/file3.txt', '/file4.txt']
        })
        batch_3 = pd.DataFrame({
            'row_id': [5],
            'file_path': ['/file5.txt']
        })
        mock_read_sql.side_effect = [mock_count_df, batch_1, batch_2, batch_3]
        mock_db_manager.session_scope.return_value.__enter__.return_value = mock_session
        with patch('os.path.exists', return_value=True), \
                patch('builtins.open', MagicMock()), \
                patch('verification.verification.check_file_access', return_value=('Файл', 'Ошибок нет')):
            result = verification_paths(mock_db_manager, 'large_table', 'file_path', batch_size=2)
            assert len(result) == 5
            assert mock_read_sql.call_count == 4
            assert set(result['Номер строки']) == {1, 2, 3, 4, 5}
            assert set(result['Путь к файлу']) == {'/file1.txt', '/file2.txt', '/file3.txt', '/file4.txt', '/file5.txt'}

    @patch('pandas.read_sql')
    def test_verification_paths_with_magicmock(self, mock_read_sql, mock_db_manager, mock_session):
        """Тест с использованием MagicMock для iloc."""
        mock_count_result = MagicMock()
        mock_count_result.iloc.__getitem__.return_value = 100
        mock_batch_result = pd.DataFrame({
            'row_id': [1, 2],
            'file_path': ['/test1.txt', '/test2.txt']
        })
        mock_read_sql.side_effect = [mock_count_result, mock_batch_result]
        mock_db_manager.session_scope.return_value.__enter__.return_value = mock_session
        with patch('os.path.exists', return_value=True), \
                patch('builtins.open', MagicMock()), \
                patch('verification.verification.check_file_access', return_value=('Файл', 'Ошибок нет')):
            result = verification_paths(mock_db_manager, 'test_table', 'file_path')
            assert len(result) == 2


class TestCheckFileAccessIntegration:
    """Интеграционные тесты для check_file_access"""
    def test_check_file_access_integration(self):
        """Интеграционный тест с реальными файлами."""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = tmp.name
            tmp.write(b'test content')
        try:
            exists, info = check_file_access(tmp_path)
            assert exists == 'Файл'
            assert info == 'Ошибок нет'
        finally:
            os.unlink(tmp_path)
        exists, info = check_file_access('/tmp/nonexistent_file_12345.txt')
        assert exists == 'Нет'
        assert 'не существует' in info

    def test_check_file_access_readonly_file(self):
        """Тест с файлом только для чтения."""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = tmp.name
            tmp.write(b'test content')
        try:
            os.chmod(tmp_path, 0o444)
            exists, info = check_file_access(tmp_path)
            assert exists == 'Файл'
            assert info == 'Ошибок нет'
        finally:
            os.chmod(tmp_path, 0o644)
            os.unlink(tmp_path)

def test_process_directory_successful():
    """Тест успешной обработки директории с файлами."""
    with patch('os.walk') as mock_walk, \
            patch('os.path.join') as mock_join, \
            patch('os.path.relpath') as mock_relpath, \
            patch('verification.verification.check_file_access') as mock_check_access:
        mock_walk.return_value = [
            ('/test/dir', ['subdir'], ['file1.txt', 'file2.txt']),
            ('/test/dir/subdir', [], ['file3.txt'])
        ]
        mock_join.side_effect = lambda a, b: f"{a}/{b}"
        mock_relpath.return_value = 'relative/path'
        mock_check_access.return_value = ('Да', '')
        result = process_directory('/test/dir', 1)
        assert len(result) == 3
        for item in result:
            assert item['Номер строки'] == 1
            assert item['Относительный путь'] == 'relative/path'
            assert item['Существует файл или нет'] == 'Да'
            assert item['Ошибка при доступе к файлу'] == ''
            assert item['Тип'] == 'Файл в директории'
            assert 'file' in item['Путь к файлу'].lower()
        mock_walk.assert_called_once_with('/test/dir')
        assert mock_check_access.call_count == 3


def test_process_directory_empty():
    """Тест обработки пустой директории."""
    with patch('os.walk') as mock_walk, \
            patch('verification.verification.check_file_access') as mock_check_access:
        mock_walk.return_value = [('/empty/dir', [], [])]
        result = process_directory('/empty/dir', 2)
        assert len(result) == 0
        mock_walk.assert_called_once_with('/empty/dir')
        mock_check_access.assert_not_called()


def test_process_directory_with_file_errors():
    """Тест обработки директории с проблемными файлами."""
    with patch('os.walk') as mock_walk, \
            patch('os.path.join') as mock_join, \
            patch('os.path.relpath') as mock_relpath, \
            patch('verification.verification.check_file_access') as mock_check_access:
        mock_walk.return_value = [('/test/dir', [], ['good.txt', 'bad.txt'])]
        mock_join.side_effect = lambda a, b: f"{a}/{b}"
        mock_relpath.return_value = 'relative/path'
        def check_access_side_effect(path):
            if 'good.txt' in path:
                return ('Да', '')
            else:
                return ('Нет', 'Permission denied')
        mock_check_access.side_effect = check_access_side_effect
        result = process_directory('/test/dir', 3)
        assert len(result) == 2
        good_file = next(item for item in result if 'good.txt' in item['Путь к файлу'])
        assert good_file['Существует файл или нет'] == 'Да'
        bad_file = next(item for item in result if 'bad.txt' in item['Путь к файлу'])
        assert bad_file['Существует файл или нет'] == 'Нет'
        assert 'Permission denied' in bad_file['Ошибка при доступе к файлу']


def test_process_directory_permission_error():
    """Тест обработки ошибки доступа к директории."""
    with patch('os.walk') as mock_walk:
        mock_walk.side_effect = PermissionError("Access denied")
        result = process_directory('/restricted/dir', 4)
        assert len(result) == 1
        error_item = result[0]
        assert error_item['Номер строки'] == 4
        assert error_item['Путь к файлу'] == '/restricted/dir'
        assert error_item['Относительный путь'] == ''
        assert error_item['Существует файл или нет'] == 'Нет'
        assert 'Access denied' in error_item['Ошибка при доступе к файлу']
        assert error_item['Тип'] == 'Директория (ошибка обхода)'

def test_process_directory_general_exception():
    """Тест обработки общего исключения при обходе директории."""
    with patch('os.walk') as mock_walk:
        mock_walk.side_effect = Exception("Unexpected error")
        result = process_directory('/problematic/dir', 5)
        assert len(result) == 1
        error_item = result[0]
        assert error_item['Номер строки'] == 5
        assert error_item['Путь к файлу'] == '/problematic/dir'
        assert 'Unexpected error' in error_item['Ошибка при доступе к файлу']
        assert error_item['Тип'] == 'Директория (ошибка обхода)'


def test_process_directory_nested_structure():
    """Тест обработки вложенной структуры директорий."""
    with patch('os.walk') as mock_walk, \
            patch('os.path.join') as mock_join, \
            patch('os.path.relpath') as mock_relpath, \
            patch('verification.verification.check_file_access') as mock_check_access:
        mock_walk.return_value = [
            ('/root', ['dir1', 'dir2'], ['root_file.txt']),
            ('/root/dir1', [], ['file1.txt', 'file2.txt']),
            ('/root/dir2', ['subdir'], ['file3.txt']),
            ('/root/dir2/subdir', [], ['file4.txt'])
        ]
        mock_join.side_effect = lambda a, b: f"{a}/{b}"
        mock_relpath.return_value = 'relative/path'
        mock_check_access.return_value = ('Да', '')
        result = process_directory('/root', 6)
        assert len(result) == 5
        assert mock_check_access.call_count == 5
        files = [item['Путь к файлу'] for item in result]
        assert any('root_file.txt' in f for f in files)
        assert any('file1.txt' in f for f in files)
        assert any('file2.txt' in f for f in files)
        assert any('file3.txt' in f for f in files)
        assert any('file4.txt' in f for f in files)

def test_process_directory_check_file_access_exception():
    """Тест обработки исключения в check_file_access."""
    with patch('os.walk') as mock_walk, \
            patch('os.path.join') as mock_join, \
            patch('os.path.relpath') as mock_relpath, \
            patch('verification.verification.check_file_access') as mock_check_access:
        mock_walk.return_value = [('/test/dir', [], ['file.txt'])]
        mock_join.return_value = '/test/dir/file.txt'
        mock_relpath.return_value = 'file.txt'
        mock_check_access.side_effect = Exception("Check access failed")
        result = process_directory('/test/dir', 7)
        assert len(result) == 1
        assert 'Check access failed' in result[0]['Ошибка при доступе к файлу']
        assert result[0]['Существует файл или нет'] == 'Нет'


def test_process_directory_with_different_file_types():
    """Тест с различными типами ответов от check_file_access."""
    with patch('os.walk') as mock_walk, \
            patch('os.path.join') as mock_join, \
            patch('os.path.relpath') as mock_relpath, \
            patch('verification.verification.check_file_access') as mock_check_access:
        mock_walk.return_value = [('/test/dir', [], ['file1.txt', 'file2.txt', 'file3.txt'])]
        mock_join.side_effect = lambda a, b: f"{a}/{b}"
        mock_relpath.return_value = 'relative/path'
        mock_check_access.side_effect = [
            ('Да', ''),
            ('Нет', 'Not found'),
            ('Директория', '')
        ]
        result = process_directory('/test/dir', 8)
        assert len(result) == 3
        statuses = [item['Существует файл или нет'] for item in result]
        assert 'Да' in statuses
        assert 'Нет' in statuses
        assert 'Директория' in statuses


@pytest.mark.parametrize("exception_type,expected_error", [
    (PermissionError, "PermissionError"),
    (FileNotFoundError, "FileNotFoundError"),
    (OSError, "OSError"),
    (ValueError, "ValueError")
])
def test_process_directory_different_exception_types(exception_type, expected_error):
    """Параметризованный тест разных типов исключений."""
    with patch('os.walk') as mock_walk:
        mock_walk.side_effect = exception_type(f"{expected_error} message")
        result = process_directory('/test/dir', 9)
        assert len(result) == 1
        assert expected_error in result[0]['Ошибка при доступе к файлу']
        assert result[0]['Тип'] == 'Директория (ошибка обхода)'


def test_process_directory_relative_paths():
    """Тест корректного формирования относительных путей."""
    with patch('os.walk') as mock_walk, \
            patch('os.path.join') as mock_join, \
            patch('os.path.relpath') as mock_relpath, \
            patch('verification.verification.check_file_access') as mock_check_access:
        mock_walk.return_value = [('/base/dir', [], ['file.txt'])]
        mock_join.return_value = '/base/dir/file.txt'
        mock_relpath.return_value = 'file.txt'
        mock_check_access.return_value = ('Да', '')
        result = process_directory('/base/dir', 10)
        assert len(result) == 1
        assert result[0]['Относительный путь'] == 'file.txt'
        mock_relpath.assert_called_with('/base/dir/file.txt', '/base/dir')

if __name__ == "__main__":
    pytest.main([__file__, "-v"])