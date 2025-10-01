import os
from typing import Tuple, List, Dict
import pandas as pd
from sqlalchemy import text
import logging
import os

# ЖЕСТКАЯ НАСТРОЙКА ЛОГГЕРА
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log', encoding='utf-8'),
        logging.FileHandler('logs/verification.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

# ЗАСТАВЛЯЕМ SQLALCHEMY ПИСАТЬ ЛОГИ
logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)

logger = logging.getLogger('verification')

# Остальной код...


def verification_paths(db_manager, table_name, path_column, batch_size=1000) -> pd.DataFrame:
    """
    Проверяет существование файлов по путям из таблицы.
    """
    results = []

    # Используем verification_logger вместо logger
    logger.info(f"Начало верификации: таблица {table_name}, колонка {path_column}")

    with db_manager.session_scope() as session:
        connection = session.connection()
        count_query = text(f"SELECT COUNT(*) FROM {table_name}")
        total_count_result = pd.read_sql(count_query, connection)
        total_count = total_count_result.iloc[0, 0] if hasattr(total_count_result, 'iloc') else total_count_result[0][0]

        logger.info(f"Всего строк в таблице {table_name}: {total_count}")

        for offset in range(0, total_count, batch_size):
            logger.info(f"Обработка батча: offset={offset}, limit={batch_size}")

            query = text(f"""
                SELECT * 
                FROM {table_name} 
                LIMIT {batch_size} OFFSET {offset}
            """)
            batch_data = pd.read_sql(query, connection)
            logger.info(f"Получено строк в батче: {len(batch_data)}")

            for index, row in batch_data.iterrows():
                row_number = offset + index + 1
                file_path = row[path_column] if path_column in row else None

                if not file_path or not isinstance(file_path, str) or not file_path.strip():
                    results.append({
                        'Номер строки': row_number,
                        'Путь к файлу': file_path,
                        'Относительный путь': '',
                        'Существует файл или нет': 'Нет',
                        'Ошибка при доступе к файлу': 'Путь не указан или пуст',
                        'Тип': 'Невалидный путь'
                    })
                    continue

                try:
                    file_path = os.path.abspath(os.path.expanduser(file_path.strip()))
                except Exception as e:
                    results.append({
                        'Номер строки': row_number,
                        'Путь к файлу': file_path,
                        'Относительный путь': '',
                        'Существует файл или нет': 'Нет',
                        'Ошибка при доступе к файлу': f'Ошибка нормализации пути: {str(e)}',
                        'Тип': 'Невалидный путь'
                    })
                    continue

                try:
                    exists, error_info = check_file_access(file_path)
                    if exists == 'Директория':
                        results.append({
                            'Номер строки': row_number,
                            'Путь к файлу': file_path,
                            'Относительный путь': '',
                            'Существует файл или нет': exists,
                            'Ошибка при доступе к файлу': error_info,
                            'Тип': 'Директория'
                        })
                        dir_results = process_directory(file_path, row_number)
                        results.extend(dir_results)
                    else:
                        results.append({
                            'Номер строки': row_number,
                            'Путь к файлу': file_path,
                            'Относительный путь': '',
                            'Существует файл или нет': exists,
                            'Ошибка при доступе к файлу': error_info,
                            'Тип': 'Файл' if exists == 'Да' else 'Неизвестный'
                        })
                except Exception as e:
                    logger.error(f"Ошибка при проверке пути {file_path}: {e}")
                    results.append({
                        'Номер строки': row_number,
                        'Путь к файлу': file_path,
                        'Относительный путь': '',
                        'Существует файл или нет': 'Нет',
                        'Ошибка при доступе к файлу': f'Неожиданная ошибка: {str(e)}',
                        'Тип': 'Ошибка проверки'
                    })

    logger.info(f"Верификация завершена. Всего обработано записей: {len(results)}")
    return pd.DataFrame(results)

def check_file_access(file_path: str) -> Tuple[str, str]:
    """
    Проверяет доступность файла по указанному пути.
    Args:
        file_path: Абсолютный или относительный путь к файлу для проверки
    Returns:
        tuple: Кортеж из двух элементов:
            - str: 'Да' если файл доступен, 'Нет' если недоступен
            - str: Подробное описание результата проверки или ошибки
    Raises:
        PermissionError: Если нет прав доступа к файлу
        Exception: Другие ошибки ввода-вывода
    """
    try:
        # Существует ли файл по указанному пути
        if os.path.exists(file_path):
            # Файл
            if os.path.isfile(file_path):
                return 'Файл', 'Ошибок нет'
            # Директория
            elif os.path.isdir(file_path):
                return 'Директория', 'Ошибок нет'
            # Другой тип
            else:
                return 'Нет', 'Не файл и не директория'
        # Не существует
        else:
            return 'Нет', 'Файл/директория не существует'
    except Exception as e:
        # Любые другие ошибки при работе с файлом
        return 'Нет', f'Ошибка доступа: {str(e)}'

def process_directory(directory_path: str, row_number: int) -> List[Dict]:
    """Рекурсивно обрабатывает директорию и возвращает результаты для всех файлов
    Args:
        directory_path: Абсолютный или относительный путь к директории
        row_number: Количество строк
    Returns:
        List: Список с файлами внутри директории
    """
    dir_results = []
    try:
        # Проходимся рекурсивно внутри папки
        for root, dirs, files in os.walk(directory_path):
            for file_name in files:
                file_path = os.path.join(root, file_name)
                relative_path = os.path.relpath(file_path, directory_path)
                # Проверяем существование файла
                exists, error_info = check_file_access(file_path)
                # Добавляем результат
                dir_results.append({
                        'Номер строки': row_number,
                        'Путь к файлу': file_path,
                        'Относительный путь': relative_path,
                        'Существует файл или нет': exists,
                        'Ошибка при доступе к файлу': error_info,
                        'Тип': 'Файл в директории'
                })
    except Exception as e:
        dir_results.append({
                'Номер строки': row_number,
                'Путь к файлу': directory_path,
                'Относительный путь': '',
                'Существует файл или нет': 'Нет',
                'Ошибка при доступе к файлу': f'Ошибка при обходе директории: {str(e)}',
                'Тип': 'Директория (ошибка обхода)'
        })
    return dir_results

