from datetime import datetime
import os
import shutil
import pandas as pd
from openpyxl import load_workbook
from sqlalchemy import text, inspect
from app.utils.logger import sql_logger
from app.utils.logger import logger

def export_sqlite_to_excel(db_manager, excel_path=None, start_row=6):
    """
    Основная функция экспорта данных из SQLite базы данных в Excel файл, которая поддерживает
    два режима: создание нового файла или использование шаблона.
    Args:
        db_manager: Объект менеджера базы данных
        excel_path: Путь к Excel-шаблону, а если None - создается новый файл
        start_row: Номер строки, с которой начинается вставка данных, по умолчанию 6
    """
    with db_manager.session_scope() as session:
        # Получаем список всех таблиц в базе данных
        result = session.execute(text("SELECT name FROM sqlite_master WHERE type='table';"))
        tables = [table[0] for table in result.fetchall()]
        # Выбираем режим работы: новый файл или шаблон
        if excel_path is None:
            create_new_excel(session, tables, start_row)  # Создать новый файл
        else:
            copy_excel(session, excel_path, tables, start_row)  # Использовать шаблон


def copy_excel(session, excel_path, tables, start_row):
    """
    Создает копию Excel-шаблона и заполняет ее данными из базы данных.
    Args:
        session: SQLAlchemy session object для работы с базой данных
        excel_path: Путь к файлу-шаблону
        tables: Список имен таблиц для экспорта
        start_row: Номер строки начала вставки данных
    """
    # Создаем уникальную копию шаблона с порядковым номером
    dest_path = copy_with_counter(excel_path)
    # Копируем шаблон с сохранением макросов и очищаем данные
    copy_excel_with_macros(excel_path, dest_path)
    # Загружаем данные из базы в очищенный шаблон
    load_data_in_excel(session, dest_path, tables, start_row)

def copy_with_counter(source_path):
    """
    Создает копию файла с добавлением порядкового номера в имя, если файл с таким именем уже существует, увеличивает счетчик.
    Args:
        source_path: Путь к исходному файлу для копирования
    Returns:
        str: Путь к созданной копии файла
    """
    base, ext = os.path.splitext(source_path)  # Разделяем путь и расширение
    counter = 1
    # Бесконечный цикл для поиска свободного имени
    while True:
        # Формируем имя копии: базовое_имя_copyN.расширение
        dest_path = f"{base}_copy{counter}{ext}"
        # Проверяем, существует ли файл с таким именем
        if not os.path.exists(dest_path):
            # Копируем файл
            shutil.copyfile(source_path, dest_path)
            return dest_path  # Возвращаем путь к созданной копии
        counter += 1  # Увеличиваем счетчик если имя занято

def copy_excel_with_macros(source_path, dest_path):
    """
    Копирует Excel-файл с сохранением макросов и очищает его от данных, оставляя первые 5 строк.
    Args:
        source_path: Путь к исходному файлу Excel
        dest_path: Путь для сохранения копии
    """
    # Копируем файл целиком
    shutil.copyfile(source_path, dest_path)
    # Очищаем скопированный файл от данных
    clear_from_row_6_all_sheets(dest_path)


def clear_from_row_6_all_sheets(excel_path):
    """
    Очищает все листы Excel-файла, удаляя все строки начиная с 6-й строки.
    Сохраняет шапку таблицы (первые 5 строк) нетронутой.
    Args:
        excel_path: Абсолютный или относительный путь к файлу Excel
    Raises:
        Exception: Если произошла ошибка при открытии, обработке или сохранении файла
        FileNotFoundError: Если файл не существует
        PermissionError: Если нет прав на запись в файл
    """
    try:
        # Загружаем workbook из файла
        wb = load_workbook(excel_path)
        # Проходим по всем листам в workbook
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]  # Получаем объект worksheet
            # Пропускаем пустые листы
            if ws.max_row == 0:
                continue
            last_row = ws.max_row  # Определяем последнюю заполненную строку
            # Проверяем, достаточно ли строк для очистки
            if last_row < 6:
                sql_logger.warning(f"Лист '{sheet_name}' содержит меньше 6 строк - пропускаем")
                continue
            # Удаляем строки с 6-й до последней
            # delete_rows(start_row, number_of_rows)
            ws.delete_rows(6, last_row - 5)
            logger.info(f"Лист '{sheet_name}': очищено {last_row - 5} строк")
        # Сохраняем изменения в исходный файл
        wb.save(excel_path)
        logger.info(f"\nФайл успешно обработан: {excel_path}")
    except Exception as e:
        logger.error(f"\nОшибка при обработке файла: {str(e)}")
        # Пробрасываем исключение дальше для обработки на верхнем уровне
        raise

def create_new_excel(session, tables, start_row):
    """
    Создает полностью новый Excel файл и экспортирует в него данные.
    Args:
        session: SQLAlchemy session object
        tables: Список имен таблиц для экспорта
        start_row: Строка начала вставки данных
    """
    # Генерируем уникальное имя для нового файла
    dest_path = generate_new_filename("data")
    # Проходим по всем таблицам, кроме служебных
    for table_name in tables:
        if table_name in ['TableComments', 'Metadata', 'sqlite_sequence']:
            continue
        # Получаем метаданные таблицы в формате DataFrame
        df_sec = get_table_metadata_as_dataframe(session, table_name)
        # Создаем или дополняем Excel файл
        if not os.path.exists(dest_path):
            sql_logger.info(f"Создаем файл: {dest_path}")
            # Создаем новый файл и записываем метаданные
            with pd.ExcelWriter(dest_path, engine='openpyxl') as writer:
                df_sec.to_excel(writer, sheet_name=f'{table_name}', index=False, header=False)
        else:
            sql_logger.info(f"Загружаем существующий файл: {dest_path}")
            # Добавляем новый лист в существующий файл
            with pd.ExcelWriter(dest_path, engine='openpyxl', mode='a') as writer:
                df_sec.to_excel(writer, sheet_name=f'{table_name}', index=False, header=False)
    # Заполняем созданный файл данными
    load_data_in_excel(session, dest_path, tables, start_row)

def generate_new_filename(source_path):
    """
    Генерирует новое имя файла с добавлением временной метки в формате YYYYMMDD_HH:MM:SS.
    Сохраняет оригинальное расширение файла и добавляет .xlsm.
    Args:
        source_path: Путь к исходному файлу
    Returns:
        str: Новый путь к файлу с временной меткой и двойным расширением
    """
    dir_name = os.path.dirname(source_path)  # Директория файла
    base_name = os.path.basename(source_path)  # Имя файла с расширением
    name, ext = os.path.splitext(base_name)  # Разделяем имя и расширение
    # Генерируем временную метку в формате ГГГГММДД_ЧЧ:ММ:СС
    timestamp = datetime.now().strftime("%Y%m%d_%H-%M-%S")
    # Возвращаем новый путь: оригинальное_имя_метка.оригинальное_расширение.xlsm
    return os.path.join("tests/excel_file/", f"{name}_{timestamp}{ext}.xlsm")

def get_table_metadata_as_dataframe(session, table_name):
    """
    Извлекает полные метаданные таблицы и возвращает в виде транспонированного DataFrame.
    Args:
        session: SQLAlchemy session object
        table_name: Имя таблицы
    Returns:
        pd.DataFrame: DataFrame с метаданными
    """
    # Создаем DataFrame для хранения метаданных
    df_meta = pd.DataFrame(columns=['Column', 'Comment', 'Type', 'Attributes', 'Default'])
    # Получаем информацию о структуре таблицы
    inspector = inspect(session.bind)
    columns = inspector.get_columns(table_name)  # Информация о колонках
    pk_info = inspector.get_pk_constraint(table_name)  # Первичные ключи
    fk_info = inspector.get_foreign_keys(table_name)  # Внешние ключи
    # Проверяем, содержит ли таблица только id и name
    column_names = [col['name'].lower() for col in columns]
    has_only_id_and_name = ((len(column_names) == 2 and
                           'id' in column_names and
                           'name' in column_names) or table_name == 'Laboratory')
    # Обрабатываем каждую колонку
    for i, col in enumerate(columns):
        col_name = col['name']  # Имя колонки
        # Пропускаем столбец id, если в таблице только id и name
        if has_only_id_and_name and col_name.lower() == 'id':
            continue
        # Определяем тип данных
        col_type = col['type'].__visit_name__.upper() if col['type'] else 'TEXT'
        # Обрабатываем значение по умолчанию
        col_default = str('DEFAULT ' + col['default']) if col['default'] is not None else None
        # Определяем NULL/NOT NULL
        col_nullable = '' if col['nullable'] else 'NOT NULL'
        # Проверяем является ли колонка первичным ключом
        is_pk = col_name in pk_info.get('constrained_columns', [])
        pk_attr = 'PRIMARY KEY' if is_pk else ''
        if is_pk:
            pk_attr += ' AUTOINCREMENT'  # Добавляем для SQLite
        # Собираем информацию о внешних ключах
        fk_attrs = []
        for fk in fk_info:
            if col_name in fk['constrained_columns']:
                ref_table = fk['referred_table']
                ref_columns = ','.join(fk['referred_columns'])
                fk_attrs.append(f'FOREIGN KEY REFERENCES {ref_table}({ref_columns})')
        # Объединяем все атрибуты
        attrs = [attr for attr in [pk_attr, col_nullable] + fk_attrs if attr]
        col_attrs = ' '.join(attrs)
        # Пытаемся получить комментарий для колонки
        try:
            comments_query = text("""
                SELECT comment 
                FROM TableComments
                WHERE table_name = :table_name and column_name = :column_name
                limit 1
            """)
            connection = session.connection()
            # Выполняем запрос к таблице комментариев
            comments_df = pd.read_sql(
                sql=comments_query,
                con=connection,
                params={'table_name': table_name, 'column_name': col_name}
            )
            # Извлекаем комментарий, если он есть
            if not comments_df.empty:
                comments = comments_df.iloc[0]['comment']
            else:
                comments = {}
        except Exception as e:
            # Логируем ошибку, но продолжаем работу
            sql_logger.info(f"Ошибка при получении комментариев для таблицы {table_name}: {e}")
            comments = {}
        # Добавляем метаданные колонки в DataFrame
        df_meta.loc[i] = [
            comments,  # Комментарий
            col_name,  # Имя колонки
            col_type,  # Тип данных
            col_attrs,  # Атрибуты (ограничения)
            col_default  # Значение по умолчанию
        ]
    # Транспонируем DataFrame для удобного отображения в Excel
    df_spec = df_meta.reset_index(drop=True).T
    return df_spec


def load_data_in_excel(session, dest_path, tables, start_row=6):
    """
    Загружает данные из таблиц базы данных в соответствующие листы Excel файла.
    Args:
        session: SQLAlchemy session object для работы с базой данных
        dest_path: Путь к файлу с итогами
        tables: Список имен таблиц для экспорта
        start_row: Номер строки начала вставки данных
    """
    # Загружаем workbook для редактирования
    wb = load_workbook(dest_path)
    # Проходим по всем таблицам для экспорта
    for table_name in tables:
        # Получаем информацию о колонках таблицы из базы данных
        inspector = inspect(session.bind)
        columns = [col['name'] for col in inspector.get_columns(table_name)]

        # Проверяем, содержит ли таблица только id и name
        column_names_lower = [col.lower() for col in columns]
        has_only_id_and_name = (len(column_names_lower) == 2 and
                                 'id' in column_names_lower and
                                 'name' in column_names_lower)
        # Проверяем, таблица текущая - лаборатория
        laboratory_ind = (table_name == 'Laboratory')
        # Если таблица содержит только id и name, исключаем id из сравнения
        db_columns_for_comparison = [col for col in columns if not (has_only_id_and_name and col.lower() == 'id') and not (laboratory_ind and col.lower() == 'id')]
        # Проверяем существует ли лист с именем таблицы
        if table_name not in wb.sheetnames:
            logger.warning(f"Лист '{table_name}' не найден в Excel")
            continue
        ws = wb[table_name]  # Получаем worksheet
        excel_columns = []  # Список для колонок из Excel
        # Собираем названия колонок из первой строки Excel
        for col in range(1, ws.max_column + 1):
            cell_value = ws.cell(2, column=col).value
            excel_columns.append(str(cell_value) if cell_value else f"Column_{col}")
        # Проверяем соответствие колонок между БД и Excel
        if excel_columns and set(db_columns_for_comparison) != set(excel_columns):
            logger.warning(f"Столбцы не совпадают для таблицы '{table_name}':")
            logger.warning(f"БД: {db_columns_for_comparison}")
            logger.warning(f"Excel: {excel_columns}")
            logger.warning("Пропускаем...")
            continue
        # Получаем данные из таблицы БД
        if has_only_id_and_name:
            # Для таблиц с только id и name выбираем только name
            result = session.execute(text(f"SELECT name FROM {table_name}"))
            # Преобразуем результат в список значений
            result_data = [row[0] for row in result.fetchall()]
        elif laboratory_ind:
            # Получаем id сотрудника и name отдельными списками (только для таблицы Лаборатория)
            result = session.execute(text(f"SELECT name, id_worker FROM {table_name}"))
            rows = result.fetchall()
            # Объединим в один список
            result_data = [[row[0], row[1]] for row in rows]
        else:
            # Для остальных таблиц выбираем все данные
            result = session.execute(text(f"SELECT * FROM {table_name}"))
            # Обрабатываем внешние ключи и заменяем ID на name
            result_data = replace_foreign_keys_with_names(session, result, table_name, inspector)
        # Вставляем данные построчно начиная с указанной строки
        if has_only_id_and_name:
            # Для таблиц с только name - вставляем каждое значение в отдельную строку
            for row_num, cell_value in enumerate(result_data, start_row):
                ws.cell(row=row_num, column=1, value=cell_value)
        else:
            # Для обычных таблиц - вставляем строки с несколькими колонками
            for row_num, row_data in enumerate(result_data, start_row):
                for col_num, cell_value in enumerate(row_data, 1):
                    ws.cell(row=row_num, column=col_num, value=cell_value)
    # Сохраняем заполненный workbook
    wb.save(dest_path)
    logger.info(f"Экспорт завершен. Файл сохранен: {dest_path}")


def replace_foreign_keys_with_names(session, result, table_name, inspector):
    """
    Заменяет значения внешних ключей на соответствующие наименования из ссылочных таблиц.
    Пропускает столбцы, которые уже являются ID (начинаются с id_).
    Args:
        session: SQLAlchemy session object для работы с базой данных
        result: Текущие данные
        table_name: Наименование таблицы
        inspector: Инспектор для извлечения метаданных из БД
    """
    # Получаем информацию о внешних ключах
    if table_name == 'Worker':
        print("h")
    fk_info = inspector.get_foreign_keys(table_name)
    columns = [col['name'] for col in inspector.get_columns(table_name)]
    if not fk_info:
        return [list(row) for row in result.fetchall()]
    # Создаем словарь для соединения внешних ключей
    fk_mappings = {}
    for fk in fk_info:
        for constrained_col in fk['constrained_columns']:
            # Пропускаем столбцы, которые уже являются ID (начинаются с id_)
            if constrained_col.lower().startswith('id_'):
                sql_logger.info(f"Пропускаем обработку ID столбца при экспорте: {constrained_col}")
                continue
            ref_table = fk['referred_table']
            ref_columns = fk['referred_columns']
            # Ищем столбец с наименованием в ссылочной таблице
            ref_inspector = inspect(session.bind)
            ref_table_columns = [col['name'] for col in ref_inspector.get_columns(ref_table)]
            # Ищем столбец name в ссылочной таблице
            name_column = None
            for col in ref_table_columns:
                if 'name' in col.lower() in col.lower():
                    name_column = col
                    break
            # Ищем столбец id в ссылочной таблице
            id_column = None
            for col in ref_table_columns:
                if col in ref_columns or ('id' in col.lower() and not col.lower().startswith('id_')):
                    id_column = col
                    break
            if name_column and id_column and ref_columns:
                # Создаем словарь ID -> Name для ссылочной таблицы
                mapping_query = text(f"SELECT {id_column}, {name_column} FROM {ref_table}")
                mapping_result = session.execute(mapping_query)
                # Сохраняем ключи, как строки для надежного сравнения
                id_to_name_map = {str(row[0]): row[1] for row in mapping_result.fetchall()}
                fk_mappings[constrained_col] = {
                    'ref_table': ref_table,
                    'id_to_name_map': id_to_name_map
                }
    # Обрабатываем результаты

    processed_data = []
    for row in result.fetchall():
        row_dict = dict(zip(columns, row))
        processed_row = []
        for col in columns:
            value = row_dict[col]
            # Если это внешний ключ и есть совпадение, заменяем ID на Name
            if col in fk_mappings:
                try:
                    # Конвертируем значение в int для корректного поиска в словаре
                    int_value = int(value)
                    if str(int_value) in fk_mappings[col]['id_to_name_map']:
                        processed_row.append(fk_mappings[col]['id_to_name_map'][str(int_value)])
                    else:
                        processed_row.append(int_value)
                except (ValueError, TypeError):
                    # Если не удалось конвертировать в int, проверяем как строку
                    if str(value) in fk_mappings[col]['id_to_name_map']:
                        processed_row.append(fk_mappings[col]['id_to_name_map'][str(value)])
                    else:
                        processed_row.append(value)
            else:
                processed_row.append(value)
        processed_data.append(processed_row)
    return processed_data






