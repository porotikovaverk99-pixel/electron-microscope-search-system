from datetime import datetime
import os
import re
import sqlite3
from metadata.metadata import process_image
import pandas as pd

from app.utils.logger import logger, sql_logger


DIRECTORY = {
    r'(?i)^фиксато[ры]$': 'Fixative',
    r'(?i)^тем[ыа]$': 'Topic',
    r'(?i)^смол[аы]$': 'Resin',
    r'(?i)^должност[ьи]$': 'Position'
}


BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB_DIR = os.path.join(BASE_DIR, "database")
SQLITE_DB_PATH = os.path.join(DB_DIR, "system.sqlite")

class ExcelToSQLiteProcessor:
    def __init__(self, excel_path: str):
        self.excel_path = excel_path
        self.db_path = SQLITE_DB_PATH
        self.xls = pd.ExcelFile(excel_path)

    def add_images(self, sheet_name: str, table_name: str):
        logger.info(f"\nОбработка таблицы: {table_name}")
        df = pd.read_excel(self.xls, sheet_name=sheet_name)
        logger.info(df.head())
        target_block = None
        target_path = None
        target_surname = None
        target_name = None
        target_second_name = None
        target_describe = None
        target_defect = None
        pattern_block = re.compile(r'(?i)^блок[и]?$')
        pattern_path = re.compile(r'(?i)^пут[иь]?$')
        pattern_surname = re.compile(r'(?i)^фамили[ия]$')
        pattern_name = re.compile(r'(?i)^имя$')
        pattern_second_name = re.compile(r'(?i)^отчеств[оа]$')
        pattern_describe = re.compile(r'(?i)^\s*описани[ея]?\s*образц(а|ов)?\s*$')
        pattern_defect = re.compile(r'(?i)^\s*дефект(ы|а|ов|у|ом)?\s*$')

        for col in df.columns:
            if pattern_block.fullmatch(col.strip()):
                target_block = col
                continue
            if pattern_path.fullmatch(col.strip()):
                target_path = col
                continue
            if pattern_surname.fullmatch(col.strip()):
                target_surname = col
                continue
            if pattern_name.fullmatch(col.strip()):
                target_name = col
                continue
            if pattern_second_name.fullmatch(col.strip()):
                target_second_name = col
                continue
            if pattern_describe.fullmatch(col.strip()):
                target_describe = col
                continue
            if pattern_defect.fullmatch(col.strip()):
                target_defect = col
                continue

        if target_block is None or target_path is None or target_surname is None or target_name is None or target_second_name is None or pattern_defect is None or pattern_describe is None:
            logger.error(f"Недостаточно колонок на листе файла: {sheet_name}")
            return
        logger.info(f"Найдены столбцы таблицы: {target_block}, {target_path}, {target_surname}, {target_name}, {target_second_name}, {target_describe}, {target_defect}")
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        for _, row in df.iterrows():
            try:
                cursor.execute(
                    f"SELECT COUNT(*) FROM Block WHERE id = ?",
                    (row[target_block],)
                )
                count = cursor.fetchone()[0]
                logger.info(f"В таблице Block по id = {row[target_block]}, количество {count}")
                if count != 0:
                    conn.close()
                    logger.info(f"Запущен процесс извлечения метаданных изображения по пути: {row[target_path]}")
                    process_image(row[target_path])
                    conn = sqlite3.connect(self.db_path)
                    cursor = conn.cursor()
                    cursor.execute(
                        f"SELECT COUNT(*) FROM Images WHERE path = ?",
                        (row[target_path],)
                    )
                    count = cursor.fetchone()[0]
                    logger.info(f"Количество - {count}, изображений по пути: {row[target_path]}")
                    cursor.execute(
                        f"SELECT id FROM Images WHERE path = ?",
                        (row[target_path],)
                    )
                    result = cursor.fetchone()
                    if result is not None:
                        id_image = result[0]
                    else:
                        continue
                    cursor.execute(
                        f"SELECT id FROM Worker WHERE surname = ? and name = ? and second_name = ?",
                        (row[target_surname], row[target_name], row[target_second_name],)
                    )
                    result = cursor.fetchone()
                    if result is not None:
                        id_worker = result[0]
                    else:
                        id_worker = None
                    cursor.execute(
                        f"SELECT create_date FROM Block WHERE id = ?",
                        (row[target_block],)
                    )
                    result = cursor.fetchone()
                    if result is not None:
                        create_date = result[0]
                    else:
                        create_date = None
                    if count != 0:
                        logger.info(f"В базе есть данные по блоку: {row[target_block]}")
                        cursor.execute(
                        f"UPDATE Images SET id_block = ?, create_date = ?, id_worker = ?, describe = ?, indicator_defect = ? WHERE id = ?",
                        (row[target_block], str(create_date), id_worker, row[target_describe], row[target_defect], id_image,)
                    )
                    else:
                        logger.info(f"Отсутствуют данные по блоку: {row[target_block]}. Добавляем.")
                        logger.warning(
                            f"Изображение - {row[target_path]}, не найдено! Создаем")
                        cursor.execute('''
                                       INSERT INTO Images (id_block, create_date, path, id_worker, describe, indicator_defect, subfile_type, image_width, image_length, bits_per_sample, compression, photometric_interpretation, image_description, strip_offsets, samples_per_pixel, rows_per_strip, strip_byte_counts, x_resolution, y_resolution, resolution_unit, ocr_name,
                                       ocr_date, orc_print_mag, ocr_metadata)
                                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                                       ''', (row[target_block], create_date, row[target_path], id_worker, row[target_describe], row[target_defect],
                                        None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None,))

                else:
                    logger.warning(
                        f"Блок с номером - {row[target_block]}, не найден!")

                cursor.execute(f"SELECT * FROM Images")
                rows = cursor.fetchall()
                logger.info("\nДанные в таблице Images:")
                for r in rows:
                    logger.info(r)
            except sqlite3.Error as e:
                sql_logger.error(f"Ошибка при добавлении Block в SQLite: {str(e)}")
        conn.commit()
        sql_logger.info(f"Данные сохранены в SQLite: Block")


    def add_block(self, sheet_name: str, table_name: str):
        logger.info(f"\nОбработка таблицы: {table_name}")
        df = pd.read_excel(self.xls, sheet_name=sheet_name)
        logger.info(df.head())

        target_block = None
        target_laboratory = None
        target_fixative = None
        target_resin = None
        target_topic = None
        target_date = None
        target_describe = None
        target_view = None

        pattern_block = re.compile(r'(?i)^\s*(№|\#)?\s*\d*\s*блок[иа]?\s*$')
        pattern_laboratory = re.compile(r'(?i)^лаборатори[ия]?$')
        pattern_fixative = re.compile(r'(?i)^фиксатор[ы]?$')
        pattern_resin = re.compile(r'(?i)^смол[аы]$')
        pattern_topic = re.compile(r'(?i)^тем[аы]$')
        pattern_date = re.compile(r'(?i)^дат[аы]?\s+получения?\s+образца?$')
        pattern_describe = re.compile(r'(?i)^описание$')
        pattern_view = re.compile(r'(?i)^дат(а|ы)?\s*сеанс(ов|а|у)?\s*просмотр(а|у|ов)?$')
        for col in df.columns:
            if pattern_laboratory.fullmatch(col.strip()):
                target_laboratory = col
                continue
            if pattern_block.fullmatch(col.strip()):
                target_block = col
                continue
            if pattern_fixative.fullmatch(col.strip()):
                target_fixative = col
                continue
            if pattern_resin.fullmatch(col.strip()):
                target_resin = col
                continue
            if pattern_topic.fullmatch(col.strip()):
                target_topic = col
                continue
            if pattern_date.fullmatch(col.strip()):
                target_date = col
                continue
            if pattern_describe.fullmatch(col.strip()):
                target_describe = col
                continue
            if pattern_view.fullmatch(col.strip()):
                target_view = col
                continue

        if target_laboratory is None or target_block is None or target_fixative is None or target_resin is None or target_topic is None or target_date is None or target_describe is None or target_view is None:
            logger.error(f"Недостаточно колонок на листе файла: {sheet_name}")
            return
        logger.info(
            f"Найдены столбцы таблицы: {target_block}, {target_laboratory}, {target_block}, {target_fixative}, {target_resin}, {target_describe}, {target_topic}, {target_describe}, {target_view}")

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        for _, row in df.iterrows():
            try:
                cursor.execute(
                    f"SELECT id FROM Laboratory WHERE name = ?",
                    (row[target_laboratory],)
                )
                result = cursor.fetchone()
                if result is not None:
                    id_laboratory = result[0]
                else:
                    continue

                cursor.execute(
                    f"SELECT id FROM Resin WHERE name = ?",
                    (row[target_resin],)
                )

                result = cursor.fetchone()
                if result is not None:
                    id_resin = result[0]
                else:
                    continue

                cursor.execute(
                    f"SELECT id FROM Fixative WHERE name = ?",
                    (row[target_fixative],)
                )
                result = cursor.fetchone()
                if result is not None:
                    id_fixative = result[0]
                else:
                    continue

                cursor.execute(
                    f"SELECT id FROM Topic WHERE name = ?",
                    (row[target_topic],)
                )
                result = cursor.fetchone()
                if result is not None:
                    id_topic = result[0]
                else:
                    continue

                if id_topic is not None and id_fixative is not None and id_resin is not None and id_laboratory is not None and row[target_block] is not None and row[target_date] is not None and row[target_view] is not None:
                    logger.info(f"Данные найдены в таблицах: {id_topic}, {id_fixative}, {id_resin}, {id_laboratory}, {row[target_block]}, {row[target_date]}, {row[target_view]}")
                    cursor.execute(
                        f""" SELECT count(*) FROM Block WHERE id = ?""",
                        (row[target_block],))
                    count = cursor.fetchone()[0]

                    if count != 0:
                        logger.info(
                            f"Данные найдены в таблице Block по id: {row[target_block]}. Обновление")

                        cursor.execute(
                            f"""UPDATE Block SET 
                                                    id_laboratory = ?,
                                                    id_fixative = ?,
                                                    id_resin = ?,
                                                    id_topic = ?,
                                                    create_date = ?,
                                                    describe = ?
                                    WHERE id = ?""",
                            (id_laboratory, id_fixative, id_resin, id_topic, str(row[target_date]),
                             row[target_describe], row[target_block],))
                        continue
                    else:
                        logger.info(
                            f"Данные не найдены в таблице Block по id: {row[target_block]}. Добавляем")

                        cursor.execute(
                        f""" INSERT INTO Block (id, id_laboratory, id_fixative, id_resin, id_topic, create_date, describe)
                        VALUES (?, ?, ?, ?, ?, ?, ?)""",
                        (row[target_block], id_laboratory, id_fixative, id_resin, id_topic, str(row[target_date]), row[target_describe],))

                        cursor.execute(
                    f""" INSERT INTO ViewingSessions (id_block, date_viewing)
                                        VALUES (?, ?)""",
                    (row[target_block], row[target_view],))
                else:
                    logger.warning(
                        f"Данные не найдены в таблицах: {id_topic}, {id_fixative}, {id_resin}, {id_laboratory}, {row[target_block]}, {row[target_date]}, {row[target_view]}")

                cursor.execute(f"SELECT * FROM Block")
                rows = cursor.fetchall()
                logger.info(f"\nДанные в таблице Block:")
                for r in rows:
                    logger.info(r)
                cursor.execute(f"SELECT * FROM ViewingSessions")
                rows = cursor.fetchall()
                logger.info(f"\nДанные в таблице ViewingSessions:")
                for r in rows:
                    logger.info(r)
            except sqlite3.Error as e:
                sql_logger.error(f"Ошибка при добавлении Block, ViewingSessions в SQLite: {str(e)}")
        conn.commit()
        sql_logger.info(f"Данные сохранены в SQLite: Block, ViewingSessions")



    def add_laboratory(self, sheet_name: str, table_name: str):
        logger.info(f"\nОбработка таблицы: {table_name}")
        df = pd.read_excel(self.xls, sheet_name=sheet_name)
        logger.info(df.head())

        target_laboratory = None
        target_surname = None
        target_name = None
        target_second_name = None
        pattern_laboratory = re.compile(r'(?i)^наименовани[ея]?$')
        pattern_surname = re.compile(r'(?i)^фамили[ия]$')
        pattern_name = re.compile(r'(?i)^имя$')
        pattern_second_name = re.compile(r'(?i)^отчеств[оа]$')

        for col in df.columns:
            if pattern_laboratory.fullmatch(col.strip()):
                target_laboratory = col
                continue
            if pattern_surname.fullmatch(col.strip()):
                target_surname = col
                continue
            if pattern_name.fullmatch(col.strip()):
                target_name = col
                continue
            if pattern_second_name.fullmatch(col.strip()):
                target_second_name = col
                continue

        if target_laboratory is None or target_surname is None or target_name is None or target_second_name is None:
            logger.error(f"Недостаточно колонок на листе файла: {sheet_name}")
            return
        logger.info(
            f"Найдены столбцы таблицы: {target_laboratory}, {target_surname}, {target_name}, {target_second_name}")

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        for _, row in df.iterrows():
            try:
                cursor.execute(
                    f"SELECT COUNT(*) FROM Worker WHERE surname = ? and name = ? and second_name = ?",
                    (str.strip(row[target_surname]), str.strip(row[target_name]), str.strip(row[target_second_name]),)
                )
                count = cursor.fetchone()[0]
                if count != 0:
                    cursor.execute(
                        f"SELECT id FROM Worker WHERE surname = ? and name = ? and second_name = ?",
                        (str.strip(row[target_surname]), str.strip(row[target_name]),
                         str.strip(row[target_second_name]),)
                    )
                    result = cursor.fetchone()
                    if result is not None:
                        id_worker = result[0]
                    else:
                        continue

                    cursor.execute(
                        f"SELECT count(*) FROM Laboratory WHERE name = ? and id_head_laboratory = ? ",
                        (row[target_laboratory], id_worker,)
                    )
                    count = cursor.fetchone()[0]
                    if count == 0:
                        cursor.execute(
                        f""" INSERT INTO Laboratory (name, id_head_laboratory)
                        VALUES (?, ?)""",
                        (row[target_laboratory], id_worker,))
                else:
                    logger.warning("Заведующий лаборатории не найден в списках сотрудников! Пустое поле у заведующего лаборатории")
                    cursor.execute(
                        f"SELECT count(*) FROM Laboratory WHERE name = ?",
                        (row[target_laboratory],)
                    )
                    count = cursor.fetchone()[0]
                    if count == 0:
                        cursor.execute(
                        f""" INSERT INTO Laboratory (id_head_laboratory, name)
                        VALUES (NULL, ?)""",
                        (row[target_laboratory],))

                cursor.execute(f"SELECT * FROM {table_name}")
                rows = cursor.fetchall()
                logger.warning(f"\nДанные в таблице {table_name}:")
                for r in rows:
                    logger.warning(r)
            except sqlite3.Error as e:
                sql_logger.error(f"Ошибка при добавлении {table_name} в SQLite: {str(e)}")
        conn.commit()
        sql_logger.info(f"Данные сохранены в SQLite: {table_name}")


    def add_worker(self, sheet_name: str, table_name: str):
        logger.info(f"\nОбработка таблицы: {table_name}")
        df = pd.read_excel(self.xls, sheet_name=sheet_name)
        logger.info(df.head())

        target_position = None
        target_surname = None
        target_name = None
        target_second_name = None
        target_laboratory = None
        pattern_position = re.compile(r'(?i)^должност[ьи]$')
        pattern_surname = re.compile(r'(?i)^фамили[ия]$')
        pattern_name = re.compile(r'(?i)^имя$')
        pattern_second_name = re.compile(r'(?i)^отчеств[оа]$')
        pattern_laboratory = re.compile(r'(?i)^лаборатори[ия]$')
        for col in df.columns:
            if pattern_position.fullmatch(col.strip()):
                target_position = col
                continue
            if pattern_surname.fullmatch(col.strip()):
                target_surname = col
                continue
            if pattern_name.fullmatch(col.strip()):
                target_name = col
                continue
            if pattern_second_name.fullmatch(col.strip()):
                target_second_name = col
                continue
            if pattern_laboratory.fullmatch(col.strip()):
                target_laboratory = col
                continue

        if target_laboratory is None or target_surname is None or target_name is None or target_second_name is None or target_position is None:
            logger.error(f"Недостаточно колонок на листе файла: {sheet_name}")
            return
        logger.info(
            f"Найдены столбцы таблицы: {target_laboratory}, {target_surname}, {target_name}, {target_second_name}, {target_position}")

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        for _, row in df.iterrows():
            try:
                cursor.execute(
                    f"SELECT COUNT(*) FROM Position WHERE name = ?",
                    (row[target_position],)
                )
                count = cursor.fetchone()[0]
                if count == 0:
                    cursor.execute(
                        f""" INSERT INTO Worker (surname, name, second_name, id_position)
                                            VALUES (?, ?, ?, NULL)""",
                        (row[target_surname], row[target_name], row[target_second_name],))

                else:
                    cursor.execute(
                        f"SELECT id FROM Position WHERE name = ? and delete_date is null",
                        (row[target_position],)
                    )
                    result = cursor.fetchone()
                    if result is not None:
                        id_position = result[0]
                    else:
                        continue

                    cursor.execute(
                        f"SELECT COUNT(*) FROM Worker WHERE name = ? and surname = ? and second_name = ? and id_position = ?",
                        (row[target_name], row[target_surname], row[target_second_name], id_position,)
                    )
                    count = cursor.fetchone()[0]
                    if count == 0:
                        cursor.execute(
                        f""" INSERT INTO Worker (surname, name, second_name, id_position)
                        VALUES (?, ?, ?, ?)""",
                        (row[target_surname], row[target_name], row[target_second_name], id_position))

                    cursor.execute(
                        f"SELECT COUNT(*) FROM Laboratory WHERE name = ?",
                        (row[target_laboratory],)
                    )
                    count = cursor.fetchone()[0]
                    if count != 0:
                        cursor.execute(
                        f"SELECT id FROM Laboratory WHERE name = ?",
                     (row[target_laboratory],)
                             )

                        result = cursor.fetchone()
                        if result is not None:
                            id_laboratory = result[0]
                        else:
                            continue

                        cursor.execute(
                        f"SELECT id FROM Worker WHERE name = ? and surname = ? and second_name = ? and id_position = ?",
                        (str.strip(row[target_name]), str.strip(row[target_surname]), str.strip(row[target_second_name]), id_position,)
                        )

                        result = cursor.fetchone()
                        if result is not None:
                            id_worker = result[0]
                        else:
                            continue

                        cursor.execute(
                            f"SELECT COUNT(*) FROM List0fWorkerInLaboratory WHERE id_worker = ? and id_laboratory = ?",
                        (id_worker, id_laboratory,)
                        )

                        count = cursor.fetchone()[0]
                        if count == 0:
                            cursor.execute(
                            f""" INSERT INTO List0fWorkerInLaboratory (id_worker, id_laboratory)
                                                            VALUES (?, ?)""",
                            (id_worker, id_laboratory,))

                cursor.execute(f"SELECT * FROM Worker")
                rows = cursor.fetchall()
                logger.info(f"\nДанные в таблице Worker:")
                for r in rows:
                    logger.info(r)
                cursor.execute(f"SELECT * FROM List0fWorkerInLaboratory")
                rows = cursor.fetchall()
                logger.info(f"\nДанные в таблице List0fWorkerInLaboratory:")
                for r in rows:
                    logger.info(r)
            except sqlite3.Error as e:
                sql_logger.error(f"Ошибка при добавлении List0fWorkerInLaboratory, Worker в SQLite: {str(e)}")
        conn.commit()
        sql_logger.info(f"Данные сохранены в SQLite: List0fWorkerInLaboratory, Worker")

    def add_name_in_directory(self, sheet_name: str, table_name: str):
        logger.info(f"\nОбработка таблицы: {table_name}")
        df = pd.read_excel(self.xls, sheet_name=sheet_name)
        logger.info(df.head())

        target_column = None
        pattern = re.compile(r'(?i)^наименовани[ея]$')
        for col in df.columns:
            if pattern.fullmatch(col.strip()):
                target_column = col
                break

        if target_column is None:
            logger.error(f"Недостаточно колонок на листе файла: {sheet_name}")
            return
        logger.info(
            f"Найдены столбцы таблицы: {target_column}")
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        for _, row in df.iterrows():
                try:
                    cursor.execute(
                    f"SELECT COUNT(*) FROM {table_name} WHERE name = ?",
                    (row[target_column],)
                    )
                    count = cursor.fetchone()[0]
                    if count == 0:
                        cursor.execute(
                        f"""
                        INSERT INTO {table_name} (name, create_date, delete_date)
                        VALUES (?, ?, NULL)
                        """,
                        (row[target_column], datetime.now().strftime('%Y-%m-%d %H:%M:%S')))

                    cursor.execute(f"SELECT * FROM {table_name}")
                    rows = cursor.fetchall()
                    logger.warning(f"\nДанные в таблице {table_name}:")
                    for r in rows:
                        logger.warning(r)

                except sqlite3.Error as e:
                    sql_logger.error(f"Ошибка при добавлении {table_name} в SQLite: {str(e)}")
        conn.commit()
        sql_logger.info(f"Данные сохранены в SQLite: {table_name}")


    def process_all_sheets(self):
        worker = re.compile(r'(?i)^сотрудник[и]?$')
        block = re.compile(r'(?i)^блок[и]?$')
        laboratory = re.compile(r'(?i)^лаборатори[ия]?$')
        images = re.compile(r'(?i)^изображени[яе]?$')

        for sheet_name in self.xls.sheet_names:
            for pattern, table_name in DIRECTORY.items():
                if re.fullmatch(pattern, sheet_name):
                        logger.info(f"Совпадение: '{sheet_name}' -> таблица '{table_name}'")
                        self.add_name_in_directory(sheet_name, table_name)
            if worker.fullmatch(sheet_name):
                    table_name = 'Worker'
                    logger.info(f"Совпадение: '{sheet_name}' -> таблица '{table_name}'")
                    self.add_worker(sheet_name, table_name)
            if laboratory.fullmatch(sheet_name):
                    table_name = 'Laboratory'
                    logger.info(f"Совпадение: '{sheet_name}' -> таблица '{table_name}'")
                    self.add_laboratory(sheet_name, table_name)
            if block.fullmatch(sheet_name):
                    table_name = 'Block'
                    logger.info(f"Совпадение: '{sheet_name}' -> таблица '{table_name}'")
                    self.add_block(sheet_name, table_name)
            if images.fullmatch(sheet_name):
                    table_name = 'Images'
                    logger.info(f"Совпадение: '{sheet_name}' -> таблица '{table_name}'")
                    self.add_images(sheet_name, table_name)

