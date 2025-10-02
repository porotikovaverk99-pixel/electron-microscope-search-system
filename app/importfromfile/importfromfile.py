import re
import pandas as pd
from sqlalchemy import inspect, text
from app.database.session import DatabaseManager
from app.utils.logger import sql_logger

def import_excel_to_db(db_manager: DatabaseManager, excel_path: str):
    """Главная функция импорта из файла в БД.
    Args:
        db_manager: Контекстный менеджер для работы с сессией БД
        excel_path: Путь в excel-файлу
    Returns:
        Ничего
    Raises:
        Ошибка импорта данных из Excel
    """
    try:
        # Читаем данные из файла
        excel_data = pd.ExcelFile(excel_path)
        # Создаем сессию через контекстный менеджер для работы с БД
        with db_manager.session_scope() as session:
            # Проходимся циклом по листам в файле
            for sheet_name in excel_data.sheet_names:
                # Считываем служебную информацию (первые 5 строк файла)
                metadata_df = pd.read_excel(excel_data, sheet_name=sheet_name, nrows=5, header=None)
                # Создаем таблицы на основе служебной информации
                create_table_from_metadata(metadata_df, sheet_name, session)
                # Проверяем и импортируем данные в созданные таблицы в БД
                validate_and_import_excel(session, excel_path, sheet_name)
                # Добавляем дополнительные комментарии для интефрейса
                add_multiple_comments(session)
    except Exception as e:
        # Если произошла ошибка - логируем, как ошибку, в файл
        sql_logger.error("Ошибка импорта данных из Excel", extra={
            "error": str(e),
            "error_type": type(e).__name__,
            "excel_file": excel_path
        })
        raise


def create_table_from_metadata(df_spec, table_name, session):
    """Главная функция импорта из файла в БД.
    Args:
        df_spec: Служебная информация (первые 5 строк таблицы)
        table_name: Наименование таблицы (лист из файла excel)
        session: Открытая сессия через менеджер
    """
    # Делаем срез для получения наименования колонок таблицы
    columns = [str(col).strip() for col in df_spec.iloc[1]]
    column_metadata = []
    # Проверяем, есть ли столбец "id" в таблице
    has_code_column = any(col.lower() == 'id' for col in columns)
    # Если нет столбца "id", добавляем его как автоинкрементный первичный ключ
    if not has_code_column:
        column_metadata.append('"id" INTEGER PRIMARY KEY AUTOINCREMENT')
    # Создаем таблицу с комментариями для интерфейса
    create_column_comment(session)
    # Проходим циклом по полученным колонкам из файла
    for i, col in enumerate(columns):
        # Если пусто, то пропускаем
        if pd.isna(col):
            continue
        # Наименование колонки для таблицы
        col_name = col
        # Пропускаем добавление "id", если мы уже добавили его выше
        if col_name.lower() == 'id' and not has_code_column:
            continue
        # Получаем комментарий для колонки из служебной информации
        col_comment = str(df_spec.iloc[0, i]).upper() if len(df_spec) > 0 else None
        # Получаем тип колонки из служебной информации
        col_type = str(df_spec.iloc[2, i]).upper() if len(df_spec) > 2 else 'TEXT'
        # Получаем зависимости для колонки из служебной информации
        col_attrs = str(df_spec.iloc[3, i]) if len(df_spec) > 3 else ''
        # Получаем значение по умолчанию из служебной информации
        col_default = str(df_spec.iloc[4, i]) if len(df_spec) > 4 else None
        # Добавляем строки в таблицу комментариев в виде наименование_таблицы-комментарий
        add_comment(session, table_name, col_name, col_comment)
        # Создание формата для сохранения значения по умолчанию
        col_def = f'"{col_name}" {col_type}'
        # Проверка на служебные слова (приватный ключ, уникальные значения и т.д.) и их добавление, если найдено соответствие
        if 'PRIMARY KEY' in col_attrs.upper():
            col_def += ' PRIMARY KEY'
        if 'AUTOINCREMENT' in col_attrs.upper():
            col_def += ' AUTOINCREMENT'
        if 'UNIQUE' in col_attrs.upper() and 'PRIMARY KEY' not in col_attrs.upper():
            col_def += ' UNIQUE'
        if 'NOT NULL' in col_attrs.upper():
            col_def += ' NOT NULL'
        if 'DEFAULT' in col_default.upper():
            col_def += f" {col_default}"
        # Обработка внешних ключей с поиском кода по наименованию
        if 'FOREIGN KEY' in col_attrs.upper() or 'REFERENCES' in col_attrs.upper():
            # Проверка на шаблон, связанный с зависимостями
            fk_match = re.search(r'REFERENCES\s+([^\s(]+)\s*\(([^)]+)\)', col_attrs, re.IGNORECASE)
            if fk_match:
                ref_table = fk_match.group(1)
                ref_column = fk_match.group(2)
                col_def += f' REFERENCES {ref_table}({ref_column})'
        # Добавление данных для колонки после проверок
        column_metadata.append(col_def)
    # Формирование запроса для создания таблицы
    create_sql = f"CREATE TABLE IF NOT EXISTS {table_name} (\n    "
    create_sql += ",\n    ".join(column_metadata)
    create_sql += "\n);"
    if not compare_with_expected(session, table_name, create_sql):
        # Удаление таблицы перед созданием, если структура в бд не совпадает со структурой текущего листа
        remove_table_before_create(session, table_name)
    # Разделение запроса на нескольких запросов по ;
    queries = [q.strip() for q in create_sql.split(";") if q.strip()]
    # Выполнение последовательностей запросов
    for query in queries:
        session.execute(text(query))
        session.commit()


def find_code_column_in_table(session, table_name):
    """ Ищет столбец 'id' в указанной таблице
    Args:
        table_name: Наименование таблицы (лист из файла excel)
        session: Открытая сессия через менеджер
    """
    try:
        # Получаем информацию о столбцах таблицы
        query = text(f"PRAGMA table_info({table_name})")
        result = session.execute(query)
        columns = result.fetchall()
        # Ищем столбец с 'id' в названии
        for column in columns:
            col_name = column[1]  # Имя столбца находится во втором элементе
            if 'id' in col_name.lower():
                return col_name
        return None
    except Exception as e:
        print(f"Ошибка при поиске столбца 'id' в таблице {table_name}: {e}")
        return None

def create_column_comment(session):
    """ Создание таблицы комментариев.
    Args:
        session: Открытая сессия через менеджер
    """
    # Если таблица комментариев созданы - требуется удалить
    remove_table_before_create(session, "ColumnComments")
    # Создание таблицы заново
    session.execute(text("""
        CREATE TABLE IF NOT EXISTS TableComments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            table_name TEXT,
            column_name TEXT,
            comment TEXT
        );
    """))

def remove_table_before_create(session, table_name):
    """ Удаление таблицы перед созданием.
    Args:
        session: Открытая сессия через менеджер
        table_name: Таблица, которую требуется удалить
    Raises:
        Ошибка при удалении таблицы
    """
    try:
        # Cоздаем объект инспектора базы данных, который позволяет получать метаинформацию о структуре БД
        inspector = inspect(session.bind)
        # Ищем наименование таблицы в структуре БД
        if table_name in inspector.get_table_names():
            # Удаляем таблицу
            session.execute(text(f"DROP TABLE IF EXISTS {table_name}"))
            session.commit()
            sql_logger.warning(f"Таблица {table_name} удалена перед созданием новой версии")
    except Exception as e:
        sql_logger.error(f"Ошибка при удалении таблицы: {str(e)}")
        raise

def add_comment(session, table: str, column: str, comment: str):
    """Главная функция импорта из файла в БД.
    Args:
        session: Открытая сессия через менеджер
        table: Наименование таблицы
        column: Наименование колонки
        comment: Комментарий для колонки
    Returns:
        Если успешно добавлено, то True
    Raises:
        Ошибка при добавлении комментария в базу данных
    """
    try:
        # Если наименование таблицы и колонка на соответствие шаблону (любой word-символ (буквы, цифры, нижнее подчеркивание))
        if not all(re.fullmatch(r'^\w+$', x) for x in [table, column]):
            raise ValueError("Некорректное имя таблицы или столбца")
        # Если наименование соответствует шаблону, то добавляем комментарий
        session.execute(
            text("INSERT OR REPLACE INTO TableComments (table_name, column_name, comment) VALUES (:t, :c, :cmt)"),
            {"t": table, "c": column, "cmt": comment}
        )
        return True
    except Exception as e:
        sql_logger.error(f"Ошибка при добавлении комментария в базу данных: {e}")
        return False


def compare_with_expected(session, table_name: str, expected_create_sql: str) -> bool:
    """Сравнивает структуру существующей таблицы в БД с ожидаемой структурой из SQL CREATE TABLE.

    Args:
        session: Открытая сессия SQLAlchemy для подключения к БД
        table_name: Наименование таблицы для проверки
        expected_create_sql: SQL-запрос CREATE TABLE с ожидаемой структурой
    Returns:
        bool: True если структуры совпадают, False если отличаются или произошла ошибка
    Raises:
        Ошибка при сравнении
    """
    try:
        # Парсим ожидаемые колонки из SQL CREATE TABLE выражения, превращая в {имя_колонки: тип_данных}
        expected_columns = get_expected_columns(expected_create_sql)
        # Выполняем SQLite PRAGMA запрос для получения информации о таблице, получаем метаинформацию о колонках таблицы
        cursor = session.execute(text(f"PRAGMA table_info({table_name})"))
        # Создаем словарь актуальных колонок из результата запроса: row[1] - имя колонки, row[2] - тип данных
        actual_columns = {row[1]: row[2].upper() for row in cursor.fetchall()}
        # Если отличаются наборы колонок - структуры не совпадают
        if set(expected_columns.keys()) != set(actual_columns.keys()):
            return False
        # Проверяем соответствие типов данных для каждой колонки
        for col_name, expected_type in expected_columns.items():
            if actual_columns.get(col_name) != expected_type:
                return False
        # Все проверки пройдены - структуры идентичны
        return True
    except Exception as e:
        # Логируем ошибку при возникновении исключения
        sql_logger.error(f"Ошибка при сравнении: {e}")
        return False

def get_expected_columns(create_table_sql: str) -> dict:
    """ Преобразование запроса sql в требуемый формат для создания таблицы.
    Args:
        create_table_sql: SQL запрос создания таблицы (CREATE TABLE...)
    Returns:
        dict: Словарь вида {'имя_колонки': 'тип_данных'}
              Например: {'id': 'INTEGER', 'name': 'TEXT', 'age': 'INTEGER'}
    """
    # Удаляем однострочные SQL комментарии
    clean_sql = re.sub(r'--.*?$', '', create_table_sql, flags=re.MULTILINE)
    # Убираем переносы строк, заменяя их на пробелы
    clean_sql = ' '.join(clean_sql.splitlines())
    # Убираем лишние пробелы, табуляцию и переносы, оставляя по одному пробелу между словами
    clean_sql = ' '.join(clean_sql.split())
    # Исправляем синтаксис: убираем запятые перед закрывающей скобкой для корректного парсинга SQL
    clean_sql = re.sub(r',\s*\)', ')', clean_sql)
    # Ищем определение столбцов таблицы внутри CREATE TABLE выражения и извлекаем содержимое между скобками после названия таблицы
    match = re.search(r'CREATE TABLE IF NOT EXISTS \w+\s*\((.*?)\)', clean_sql, re.IGNORECASE)
    # Если пусто, то будет вызвано исключение
    if not match:
        raise ValueError("Неверный формат CREATE TABLE")
    # Извлекаем содержимое скобок из CREATE TABLE - определение столбцов
    columns_def = match.group(1)
    # Создаем словарь для хранения колонок: {имя_колонки: тип}
    columns = {}
    # Разделяем определение колонок по запятым, но игнорируем запятые внутри скобок, проверяем через шаблон, что после запятой нет закрывающей скобки без открывающей
    for col_def in re.split(r',\s*(?![^()]*\))', columns_def):
        # Убираем лишние пробелы в начале и конце определения колонки
        col_def = col_def.strip()
        # Пропускаем пустые определения
        if not col_def:
            continue
        # Парсим определение отдельной колонки
        col_match = re.match(
            r'^["`]?(\w+)["`]?\s+(\w+(?:\(\d+\))?)(?:\s|$)',
            col_def,
            re.IGNORECASE  # Игнорируем регистр
        )
        # Если нашли соответствие паттерну
        if col_match:
            # Извлекаем имя колонки (первая группа)
            col_name = col_match.group(1)
            # Извлекаем тип данных и убираем параметры в скобках
            col_type = col_match.group(2).split('(')[0].upper()  # Приводим к верхнему регистру
            # Добавляем в словарь колонок
            columns[col_name] = col_type
    # Возвращаем словарь с колонками {имя: тип}
    return columns


def validate_and_import_excel(session, excel_path, table_name):
    """ Преобразование запроса sql в требуемый формат для создания таблицы.
    Args:
        excel_path: Путь к excel файлу
        table_name: Наименование таблицы (лист из файла excel)
        session: Открытая сессия через менеджер
    Returns:
        bool: True, если есть данные для добавления, если False - нет
    Raises:
        Ошибка при импорте данных
    """
    try:
        # Cоздаем объект инспектора базы данных, который позволяет получать метаинформацию о структуре БД
        inspector = inspect(session.bind)
        # Ищем наименование таблицы в структуре БД
        if table_name not in inspector.get_table_names():
            raise ValueError(f"Таблица {table_name} не существует в БД")
        # Считываем наименования колонок из файла
        header = pd.read_excel(excel_path, sheet_name=table_name, nrows=1, header=1)
        # Считываем текстовые данные
        data = pd.read_excel(excel_path, header=None, sheet_name=table_name, skiprows=5)
        data.columns = header.columns
        # если есть столбец с датой создания, то необходимо преобразовать данные в текст
        if 'create_date' in data.columns:
            data = convert_column_to_string(data, 'create_date')
        # если есть столбец с датой просмотра, то необходимо преобразовать данные в текст
        if 'date_viewing' in data.columns:
            data = convert_column_to_string(data, 'date_viewing')
        # Получим схему бд из sqlite
        db_schema = get_sqlite_table_schema(session, table_name)
        # Проверка соответствия типов данных столбцов DataFrame ожидаемой схеме БД
        # Обработка внешних ключей с поиском кода по наименованию
        data = process_foreign_keys(session, table_name, data, inspector)
        issues = validate_column_types(data, db_schema)
        # Если найдены несоответствия, то логируем проблему
        if issues:
            sql_logger.error("Найдены несоответствия:")
            for issue in issues:
                sql_logger.error(f" - {issue}")
            raise ValueError
        else:
            sql_logger.info("Все типы столбцов соответствуют схеме БД")
        if 'create_date' in data.columns:
            data = convert_column_to_string(data, 'create_date')
        if 'date_viewing' in data.columns:
            data = convert_column_to_string(data, 'date_viewing')
        # Получение списка столбцов с ограничением NOT NULL из таблицы БД
        not_null_columns = get_not_null_columns(session, table_name)
        # Подготовка DataFrame: замена NaN значений в NOT NULL столбцах на "Не найдено"
        data = prepare_dataframe(data, not_null_columns)
        # Фильтрация строк: удаление всех строк, содержащих значение "Не найдено" в любом столбце
        data = data[~data.isin(['Не найдено']).any(axis=1)]
        # Проверка на пустой DataFrame после фильтрации
        if data.empty:
            sql_logger.error("Excel файл пустой после фильтрации некорректных данных")
            return False
        # Получение информации о столбцах таблицы БД через инспектор SQLAlchemy
        columns_info = inspector.get_columns(table_name)
        # Создание словаря с информацией о столбцах БД: {имя_столбца: тип_данных}
        db_columns = {col['name']: col['type'] for col in columns_info}
        # Получение множеств столбцов для сравнения
        excel_columns = set(data.columns)  # Столбцы из Excel файла
        db_columns_set = set(db_columns.keys())  # Столбцы из таблицы БD
        # Проверка, что все столбцы из Excel существуют в таблице БД
        if not excel_columns.issubset(db_columns_set):
            # Находим столбцы, которые есть в Excel, но отсутствуют в БД
            missing_cols = excel_columns - db_columns_set
            raise ValueError(f"В таблице БД отсутствуют столбцы: {missing_cols}")
        # Фильтрация данных: удаление записей, которые уже существуют в БД
        data = filter_existing_records(session, table_name, data)
        # Получение engine для подключения к БД
        engine = session.get_bind()
        # Проверка, что после всех фильтраций остались данные для вставки
        if not data.empty:
            # Вставка данных в таблицу БД
            data.to_sql(
                name=table_name,  # Название целевой таблицы
                con=engine,  # Подключение к БД
                if_exists='append',  # Режим добавления новых записей
                index=False  # Не включать индекс DataFrame в таблицу
            )
            sql_logger.info(f"Успешно добавлено {len(data)} записей")
            return True
        else:
            sql_logger.warning("Нет новых данных для добавления")
            return False
    except Exception as e:
        sql_logger.error(f"Ошибка при импорте данных: {str(e)}")
        return False


def process_foreign_keys(session, table_name, data, inspector):
    """Обрабатывает внешние ключи, заменяя наименования на соответствующие коды
        Args:
            data: Данные из файла
            table_name: Наименование таблицы (лист из файла excel)
            session: Открытая сессия через менеджер
            inspector: Инспектор для получения метаданных из БД
        Returns:
            Данные (обновленные или нет) из файла
    """
    try:
        # Получаем информацию о внешних ключах таблицы
        foreign_keys = inspector.get_foreign_keys(table_name)
        for fk_info in foreign_keys:
            # Информация о внешнем ключе
            constrained_columns = fk_info['constrained_columns']  # Столбцы в текущей таблице
            referred_table = fk_info['referred_table']  # Таблица, на которую ссылаемся
            referred_columns = fk_info['referred_columns']  # Столбцы в ссылочной таблице
            # Для каждого столбца с внешним ключом
            for constrained_col in constrained_columns:
                # Пропускаем столбцы, которые уже являются кодами
                if constrained_col.lower().startswith('id_'):
                    sql_logger.info(f"Пропускаем обработку ID столбца: {constrained_col}")
                    continue
                if constrained_col in data.columns:
                    # Проверяем, ссылается ли внешний ключ на столбец с наименованием
                    is_name_reference = any('name' in ref_col.lower()
                                            for ref_col in referred_columns)
                    if is_name_reference:
                        # Ищем столбец "id" в ссылочной таблице
                        code_column = find_code_column_in_table(session, referred_table)
                        if code_column:
                            # Создаем словарь соответствия наименований кодам
                            name_to_code_map = create_name_to_code_mapping(session, referred_table, referred_columns[0],
                                                                           code_column)
                            # Заменяем наименования на коды в данных
                            data[constrained_col] = data[constrained_col].map(name_to_code_map)
                            sql_logger.info(f"Заменены наименования на коды для столбца {constrained_col} "
                                            f"(таблица {referred_table})")

        return data
    except Exception as e:
        sql_logger.error(f"Ошибка при обработке внешних ключей: {str(e)}")
        return data

def create_name_to_code_mapping(session, table_name, name_column, code_column):
    """Создает словарь соответствия наименований кодам
    Args:
            name_column: Наименование колонки
            table_name: Наименование таблицы (лист из файла excel)
            session: Открытая сессия через менеджер
            code_column: Наименование колонки с кодом
    Returns:
        Словарь соответствия наименований и кодов
    """
    try:
        query = text(f"SELECT {name_column}, {code_column} FROM {table_name}")
        result = session.execute(query)
        mapping = {row[0]: row[1] for row in result.fetchall()}
        return mapping
    except Exception as e:
        sql_logger.error(f"Ошибка при создании mapping для таблицы {table_name}: {str(e)}")
        return {}


def convert_column_to_string(df, column_name):
    """
    Преобразует указанный столбец DataFrame в строковый тип данных.
    Args:
        df: Исходный DataFrame для преобразования
        column_name: Название столбца для преобразования в строковый тип
    Returns:
        pandas.DataFrame: преобразованный столбец
    Raises:
        ValueError: Если указанный столбец не существует в DataFrame
    """
    # Проверка существования столбца в DataFrame
    if column_name not in df.columns:
        raise ValueError(f"Столбец {column_name} не существует в DataFrame")
    # Получение типа данных столбца для определения стратегии преобразования
    col_type = str(df[column_name].dtype)
    # Обработка datetime и timestamp типов
    if 'datetime' in col_type or 'Timestamp' in col_type:
        # Преобразование datetime в строку формата 'ГГГГ-ММ-ДД'
        # Замена значений NaT (Not a Time) на пустую строку
        df[column_name] = df[column_name].dt.strftime('%Y-%m-%d').replace('NaT', '')
    # Обработка object типов (обычно уже строки, но могут содержать mixed типы)
    elif 'object' in col_type:
        # Явное преобразование в строку и замена numpy.nan на пустую строку
        df[column_name] = df[column_name].astype(str).replace('nan', '')
    # Обработка всех остальных типов (int, float, bool и т.д.)
    else:
        # Простое преобразование в строковый тип
        df[column_name] = df[column_name].astype(str)
    # Возврат измененного DataFrame
    return df


def get_sqlite_table_schema(session, table_name):
    """
    Получает схему таблицы SQLite в виде словаря {имя_столбца: тип_данных}.
    Args:
        session: Сессия SQLAlchemy для выполнения запроса к базе данных
        table_name: Название таблицы для получения схемы
    Returns:
        dict: Словарь, где ключи - имена столбцов, значения - типы данных в верхнем регистре
    Raises:
        Exception: Если таблица не существует или произошла ошибка выполнения запроса
    """
    # Выполнение системного запроса PRAGMA table_info для получения метаданных таблицы
    cursor = session.execute(text(f"PRAGMA table_info({table_name})"))
    # Создание словаря схемы: {имя_столбца: тип_данных}, где row[1] - имя столбца, row[2] - тип данных
    schema = {row[1]: row[2].upper() for row in cursor.fetchall()}
    return schema

def validate_column_types(df, db_schema):
    """
    Проверяет соответствие типов данных столбцов DataFrame ожидаемой схеме БД.
    Args:
        df: DataFrame для проверки типов столбцов
        db_schema: Словарь с ожидаемой схемой данных в формате {column_name: db_type}
    Returns:
        list or None: Список сообщений о несоответствиях или None, если все столбцы соответствуют схеме
    """
    # Соответствие между типами БД и соответствующими типами pandas
    type_mapping = {
        'INTEGER': ['int64', 'int32'],  # Целочисленные типы
        'TEXT': ['object', 'string'],  # Строковые типы
        'REAL': ['float64', 'float32'],  # Числа с плавающей точкой
        'TIMESTAMP': ['datetime64[ns]'],  # Дата и время
        'DATE': ['datetime64[ns]'],  # Дата
        'BOOLEAN': ['bool']  # Логический тип
    }
    # Список для накопления сообщений о несоответствиях
    mismatches = []
    # Итерация по всем столбцам из схемы БД
    for column, db_type in db_schema.items():
        # Проверка наличия столбца в DataFrame
        if column == 'id':
            continue
        if column not in df.columns:
            mismatches.append(f"Столбец {column} отсутствует в DataFrame")
            continue
        # Получение фактического типа данных столбца в DataFrame
        pd_type = str(df[column].dtype)
        # Получение списка допустимых pandas-типов для данного типа БД
        valid_pd_types = type_mapping.get(db_type, [])
        # Проверка соответствия типа по принципу 'начинается с'
        if not any(pd_type.startswith(t) for t in valid_pd_types):
            # Особый случай: попытка преобразования к INTEGER
            if db_type == 'INTEGER':
                # Попытка автоматического преобразования нецелых чисел к integer
                df[column] = df[column].apply(try_convert_to_int)
                continue
            # Для других типов - просто фиксируем несоответствие и берем первое значение
            sample_value = df[column].head(1).values[0]
            # Формирование информативного сообщения об ошибке
            mismatches.append(
                f"Несоответствие типа в столбце {column}: "
                f"ожидается {db_type}, найдено {pd_type}, "
                f"пример значения: {sample_value}"
            )
    # Возвращаем список несоответствий или None, если все корректно
    return mismatches if mismatches else None

def try_convert_to_int(x):
    """
    Пытается преобразовать значение к целому числу (integer).
    Args:
        x: Значение для преобразования (строка, число, etc.)
    Returns:
        Строковое представление числа при успешном преобразовании,
        None при невозможности преобразования
    """
    try:
        x = int(x)  # Попытка преобразования к integer
        sql_logger.info("Данные могут быть преобразованы в integer")
        return str(x)  # Возвращаем строковое представление числа
    except (ValueError, TypeError):
        # Обработка ошибок преобразования (нечисловые данные, None и т.д.)
        sql_logger.info("Данные не могут быть преобразованы в тип integer")
        return None


def filter_existing_records(session, table_name, df):
    """
    Фильтрует записи DataFrame, оставляя только те, которых нет в базе данных.
    Сравнивает записи по всем столбцам с учетом типов данных.
    Args:
        session: Сессия SQLAlchemy для выполнения запроса к базе данных
        table_name: Название таблицы для получения схемы
        df: Данные для фильтрации
    Returns:
        Данные (после фильтрации или нет)
    """
    try:
        # Загрузка всех существующих данных из таблицы
        existing_data = pd.read_sql_table(table_name, session.connection())
        # Если в базе нет данных, возвращаем весь DataFrame
        if existing_data.empty:
            return df
        # Приводим оба DataFrame к одинаковому порядку столбцов
        common_columns = [col for col in df.columns if col in existing_data.columns]
        if not common_columns:
            sql_logger.warning("Нет общих столбцов для сравнения")
            return df
        df_compare = df[common_columns].copy()
        existing_compare = existing_data[common_columns].copy()
        # Приводим типы данных к одинаковым
        for col in common_columns:
            # Для числовых столбцов
            if pd.api.types.is_numeric_dtype(existing_compare[col]):
                df_compare[col] = pd.to_numeric(df_compare[col], errors='coerce')
                existing_compare[col] = pd.to_numeric(existing_compare[col], errors='coerce')
            # Для datetime
            elif pd.api.types.is_datetime64_any_dtype(existing_compare[col]):
                df_compare[col] = pd.to_datetime(df_compare[col], errors='coerce')
                existing_compare[col] = pd.to_datetime(existing_compare[col], errors='coerce')
            # Для всего остального - строки
            else:
                df_compare[col] = df_compare[col].astype(str)
                existing_compare[col] = existing_compare[col].astype(str)
        # Создаем MultiIndex для быстрого сравнения
        df_index = df_compare.apply(tuple, axis=1)
        existing_index = existing_compare.apply(tuple, axis=1)
        # Находим индексы новых записей
        new_indices = ~df_index.isin(existing_index)
        # Возвращаем только новые записи
        new_data = df[new_indices].copy()
        sql_logger.info(f"Найдено {len(new_data)} новых записей из {len(df)}")
        return new_data
    except Exception as e:
        sql_logger.error(f"Ошибка при фильтрации существующих записей: {e}")
        return df

def get_not_null_columns(session, table_name) -> list:
    """
    Получает список столбцов таблицы SQLite с ограничением NOT NULL.
    Args:
        session: Сессия SQLAlchemy для выполнения запроса к базе данных
        table_name: Название таблицы для анализа структуры
    Returns:
        list: Список имен столбцов, которые имеют ограничение NOT NULL
    """
    # Выполнение системного запроса PRAGMA table_info для получения метаданных таблицы
    cursor = session.execute(text(f"PRAGMA table_info({table_name})"))
    # Формирование списка столбцов с ограничением NOT NULL
    return [
        column[1] for column in cursor.fetchall()  # column[1] - имя столбца
        if column[3] == 1  # column[3] - флаг NOT NULL (1 = NOT NULL, 0 = NULL разрешен)
    ]


def prepare_dataframe(df: pd.DataFrame, not_null_cols: list) -> pd.DataFrame:
    """
    Подготавливает DataFrame для вставки в базу данных, заменяя пропущенные значения
    в столбцах с ограничением NOT NULL на значение по умолчанию.
    Args:
        df: Исходный DataFrame с данными для подготовки к вставке в БД
        not_null_cols: Список названий столбцов, которые имеют ограничение NOT NULL в целевой таблице БД
    Returns:
        Новый DataFrame с заполненными пропущенными значениями в NOT NULL столбцах
    """
    # Создание копии исходного DataFrame
    df_clean = df.copy()
    # Итерация по всем столбцам с ограничением NOT NULL
    for col in not_null_cols:
        # Проверка, что столбец существует в DataFrame
        if col in df_clean.columns:
            # Замена всех NaN/None значений в столбце на значение по умолчанию, где fillna() заменяет пропущенные значения указанной строкой
            df_clean[col] = df_clean[col].fillna("Не найдено")
    # Возврат подготовленного DataFrame
    return df_clean


def add_multiple_comments(session):
    """
    Добавляет несколько комментариев за раз
    Args:
        session: SQLAlchemy session
    """
    try:
        comments_list = [
            {
                'table_name': 'Report',
                'column_name': 'id',
                'comment': 'КОД'
            },
            {
                'table_name':'Report',
                'column_name':'name',
                'comment':'НАИМЕНОВАНИЕ'
            },
            {
                'table_name': 'Report',
                'column_name': 'create_date',
                'comment': 'ДАТА СОЗДАНИЯ ОТЧЁТА'
            },
            {
                'table_name': 'Report',
                'column_name': 'id_laboratory',
                'comment': 'КОД ЛАБОРАТОРИИ'
            },
            {
                'table_name': 'PartOfReport',
                'column_name': 'id',
                'comment': 'КОД'
            },
            {
                'table_name': 'PartOfReport',
                'column_name': 'id_report',
                'comment': 'КОД ОТЧЁТА'
            },
            {
                'table_name': 'PartOfReport',
                'column_name': 'name',
                'comment': 'НАИМЕНОВАНИЕ'
            },
            {
                'table_name': 'PartOfReport',
                'column_name': 'method',
                'comment': 'МЕТОДЫ ИССЛЕДОВАНИЯ'
            },
            {
                'table_name': 'PartOfReport',
                'column_name': 'purpose',
                'comment': 'ЦЕЛЬ ИССЛЕДОВАНИЯ'
            },
            {
                'table_name': 'PartOfReport',
                'column_name': 'purpose',
                'comment': 'ЦЕЛЬ ИССЛЕДОВАНИЯ'
            },
            {
                'table_name': 'PartOfReport',
                'column_name': 'results',
                'comment': 'РЕЗУЛЬТАТЫ ИССЛЕДОВАНИЯ'
            },
            {
                'table_name': 'PartOfReport',
                'column_name': 'conclusion',
                'comment': 'ЗАКЛЮЧЕНИЯ ИССЛЕДОВАНИЯ'
            },
            {
                'table_name': 'ListOfImages',
                'column_name': 'id',
                'comment': 'КОД'
            },
            {
                'table_name': 'ListOfImages',
                'column_name': 'id_images',
                'comment': 'КОД ИЗОБРАЖЕНИЯ'
            },
            {
                'table_name': 'ListOfImages',
                'column_name': 'id_part_of_report',
                'comment': 'КОД РАЗДЕЛА ОТЧЁТА'
            },
            {
                'table_name': 'ParticipantsOfReport',
                'column_name': 'id',
                'comment': 'КОД'
            },
            {
                'table_name': 'ParticipantsOfReport',
                'column_name': 'id_worker',
                'comment': 'КОД СОТРУДНИКА'
            },
            {
                'table_name': 'ParticipantsOfReport',
                'column_name': 'id_report',
                'comment': 'КОД ОТЧЕТА'
            },
        ]
        for comment_data in comments_list:
            query = text("""
                INSERT INTO TableComments (table_name, column_name, comment) 
                VALUES (:table_name, :column_name, :comment)
            """)
            session.execute(query, comment_data)
        session.commit()
        print(f"Добавлено {len(comments_list)} комментариев")
        return True
    except Exception as e:
        session.rollback()
        print(f"Ошибка при пакетном добавлении: {e}")
        return False





