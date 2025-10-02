import os
import json
import re
from pathlib import Path
from typing import Dict, Any, Optional
import cv2
import exifread
import sqlite3
import pandas as pd

from sqlalchemy import inspect, text
from app.utils.logger import logger, sql_logger
from datetime import datetime

# >>> ДОБАВЬТЕ ЭТИ ДВЕ СТРОКИ <<<
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
# <<< КОНЕЦ ДОБАВЛЕНИЯ <<<

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


DB_DIR = os.path.join(BASE_DIR, "database")
SQLITE_DB_PATH = os.path.join(DB_DIR, "system.sqlite")


def process_database(table_name: str, column_name: str, db_manager) -> None:
    """
    Обрабатывает данные в указанной таблице базы данных, применяя функцию process_folder
    к каждому значению в указанной колонке.
    Args:
        table_name: Наименование таблицы в базе данных для обработки
        column_name: Наименование колонки в таблице
        db_manager: Объект менеджера базы данных, который должен предоставлять
                   метод session_scope() для управления сессиями БД.
    Raises: Ошибки, возникающие в процессе выполнения (обрабатываются и логируются, но не пробрасываются выше)
    """
    try:
        # Используем контекстный менеджер для автоматического управления сессией БД
        with db_manager.session_scope() as session:
            # Создаем inspector для получения метаданных базы данных
            inspector = inspect(session.bind)
            # Проверяем существование таблицы в базе данных
            if table_name not in inspector.get_table_names():
                # Если таблица не найдена - вызываем исключение
                raise ValueError(f"Таблица {table_name} не существует в БД")
            # Загружаем все данные из таблицы в pandas DataFrame
            data = pd.read_sql_table(table_name, session.connection())
            # Проверяем существование указанной колонки в загруженных данных
            if column_name in data.columns:
                sql_logger.info(f"Колонка {column_name} существует")
            else:
                # Если колонка не найдена - логируем предупреждение и вызываем исключение
                sql_logger.warning(f"Колонки {column_name} не существует")
                raise ValueError(f"Колонки {column_name} не существует")
            # Применяем функцию process_folder к каждому значению в указанной колонке
            data[column_name].apply(lambda x: process_folder(session, x))
    except Exception as e:
        # Перехватываем все исключения, которые могут возникнуть в процессе:
        sql_logger.error(f"Ошибка при импорте данных: {str(e)}")
        raise e

def process_folder(session: Any, folder_path: str, mode: str = 'None', table_name: str = 'Images', column_name: str = 'path') -> None:
    """ Процесс обработки папки с изображениями для извлечения метаданных, сохранения их в файл, базу данных.
    Args:
        session: Открытая сессия через менеджер
        folder_path: Открытая сессия через менеджер
        mode: Режим добавления или удаления
        table_name: Имя таблицы
        column_name: Имя колонки
    Returns:
        None
    """
    # Проверка существования папки
    if not os.path.exists(folder_path):
        logger.error(f"Папка не найдена: {folder_path}")
        return
    total_files = 0
    processed_files = 0
    logger.info(f"Начало обработки папки: {folder_path}")
    # Циклом проходимся по файлам в папке
    for root, _, files in os.walk(folder_path):
        for file in files:
            file_path = os.path.join(root, file)
            # Подсчитываем количество файлов
            total_files += 1
            try:
                process_image(session, file_path)
                processed_files += 1
            except Exception as e:
                logger.error(f"Критическая ошибка при обработке {file_path}: {str(e)}", exc_info=True)
    logger.info(f"Обработано файлов: {processed_files}/{total_files}")

def process_image(session: Any, image_path: str, mode: str = 'None', table_name: str = 'Images', column_name: str = 'path') -> None:
    """ Процесс обработки папки с изображениями для извлечения метаданных, сохранения их в файл, базу данных.
    Args:
        session: Открытая сессия через менеджер
        image_path: Открытая сессия через менеджер
        mode: Режим добавления или удаления
        table_name: Имя таблицы
        column_name: Имя колонки
    Returns:
        None
    """
    # Проверка существования изображения
    if not os.path.exists(image_path):
        logger.error(f"Изображение не найдено: {image_path}")
        return
    metadata = {}
    text = {}
    logger.info(f"Начало обработки изображения: {image_path}")
    try:
        # Проверяем расширение файлов
        if image_path.lower().endswith(('.tif', '.jpg', '.png', '.tiff',)):
            logger.info(f"Файл нужного типа {image_path}")
        else:
            logger.error(f"Файл не нужного типа {image_path}")
            return
        # Обработка изображения и извлечения текстовых данных
        exif_data = get_exif_exifread(image_path)
        # Обработка изображения и извлечения данных с него
        ocr_data = get_tesseract(image_path)
        # Если результат извлечения метаданных не пуст, то предобрабатываем результаты и сохраняем данные в файл
        if exif_data or ocr_data:
            # Предобработка полученных метаданных
            metadata[image_path] = exif_data
            text[image_path] = parse_metadata(ocr_data['text'])
            # Сохранение метаданных в файл
            save_to_file(image_path, metadata[image_path], text[image_path])
            # Сохраняем метаданные в базу данных
            save_to_sqlite(session, metadata, text, mode, table_name, column_name)
        else:
            logger.warning(f"Нет метаданных exif или ocr_data в файле {image_path}")
    except Exception as e:
        logger.error(f"Критическая ошибка при обработке {image_path}: {str(e)}", exc_info=True)

def get_exif_exifread(file_path: str) -> Dict[str, Any]:
    """ Получение exif-данных из изображения по его пути
    Args:
        file_path: путь файла
    Returns:
        Dict[str, Any]: Словарь с результатом - текстовыми метаданными с изображения
    """
    try:
        # Пробуем открыть изображение по пути для бинарного чтения
        with open(file_path, 'rb') as f:
            # Получаем данные exif из изображения
            tags = exifread.process_file(f, details=False)
            logger.info(f"Успешно извлечены EXIF-данные (exifread) из {file_path}")
            f.close()
            result = {}
            # Проходим циклом по тегам с изображения
            for tag, value in tags.items():
                # Если есть тег Image ImageDescription, предобрабатываем строку, иначе оставляем
                if 'Image ImageDescription' in tag:
                    lines = str(value).split('\r')
                    result['System'] = lines[0]
                    result['Create date'] = datetime.strptime(lines[1] + " " + lines[2], "%d/%m/%Y %H:%M")
                    str_value = " ".join(str(x) for x in lines[3:] if x != "" and x is not None)
                else:
                    str_value = str(value)
                # Сохраняем значение тега
                result[tag] = str_value
            return result
    except Exception as e:
        logger.error(f"Ошибка при обработке {file_path} (exifread): {str(e)}", exc_info=True)
        return {}

def get_tesseract(file_path: str) -> Optional[Dict[Any, Any]]:
    """
    Извлекает текст с изображения с помощью OCR (Optical Character Recognition),
    используя библиотеку Tesseract
    Args:
        file_path : Путь к файлу изображения для обработки
    Returns:
        Optional[Dict[Any, Any]]: Словарь с распознанным текстом в формате {'text': List[str]}
        или None если текст не найден, или {} при ошибке
    Raises:
        Неявно логирует ошибки, но не пробрасывает исключения наружу
    """
    try:
        # Загрузка изображения в градациях серого, где cv2.IMREAD_GRAYSCALE = 0 - флаг для чтения в оттенках серого
        img = cv2.imread(file_path, cv2.IMREAD_GRAYSCALE)
        # Преобразует изображение в черно-белое для улучшения распознавания текста
        img = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
        # Медианная фильтрация для уменьшения шума
        img = cv2.medianBlur(img, 3)
        # Распознавание текста с помощью Tesseract OCR
        data = pytesseract.image_to_data(
            img,
            lang='eng',  # Язык для распознавания - английский
            config='--psm 6 --oem 3',  # Конфигурационные параметры:
            # --psm 6: Предполагает единый однородный блок текста
            # --oem 3: Использует стандартный движок LSTM
            output_type=pytesseract.Output.DICT  # Возвращает результат, как словарь
        )
        # Фильтрация и очистка распознанного текста (текст не пустой и не только пробелы, уверенность распознавания > 90%)
        texts = [t.strip() for i, t in enumerate(data['text'])
                 if t.strip() and float(data['conf'][i]) > 90]
        # Проверка наличия распознанного текста
        if not texts:
            logger.warning(f"Текст на изображении {file_path} не найден (tesseract)")
            return None
        else:
            logger.info(f"Текст на изображении {file_path} найден (tesseract)")
            return {'text': texts}  # Возвращаем словарь с распознанным текстом
    except Exception as e:
        # Обработка любых исключений в процессе OCR
        logger.error(f"Ошибка при обработке {file_path} (tesseract): {str(e)}", exc_info=True)
        return {}  # Возвращаем пустой словарь вместо None для обработки ошибок


def parse_metadata(value: list[Any]) -> dict[Any, Any]:
    """
    Парсит метаданные из списка текстовых значений и извлекает структурированную информацию.
    Args:
        value : Список текстовых значений для анализа
    Returns:
        dict[Any, Any]: Словарь с извлеченными метаданными в структурированном формате.
    """
    result = {}
    # Объединяем все значения в один текст для упрощения поиска
    text = " ".join(value)
    # Поиск имени/идентификатора
    name = [word for word in value if '_' in word]
    if name:
        result['Name'] = name[0]  # Первое найденное имя с подчеркиванием
    else:
        result['Name'] = None  # Имя не найдено
    # Паттерны для поиска дат в различных форматах
    date_patterns = [
        r"\b\d{2}\.\d{2}\.\d{4}\b",  # DD.MM.YYYY
        r"\b\d{4}-\d{2}-\d{2}\b",  # YYYY-MM-DD
        r"\b\d{2}/\d{2}/\d{2}\b",  # MM/DD/YY
        r"\b\d{1,2}/\d{1,2}/\d{2,4}\b",  # M/D/YY или M/D/YYYY
    ]
    # Поиск даты создания - проверяем все форматы пока не найдем совпадение
    for pattern in date_patterns:
        dates = re.findall(pattern, text)
        if dates:
            result['Create Date'] = dates[0]  # Первая найденная дата
            break
        else:
            result['Create Date'] = None  # Дата не найдена
    # Поиск времени создания в формате HH:MM
    time_pattern = r"\b\d{2}:\d{2}\b"
    times = re.findall(time_pattern, text)
    if times:
        result['Create Time'] = times[0]  # Первое найденное время
    else:
        result['Create Time'] = None  # Время не найдено
    # Извлечение значения "Print Mag"
    pattern = r"Print Mag:\s*(.+?)\s+in\b"
    matches = re.findall(pattern, text, re.DOTALL)
    result['Print Mag'] = None
    for match in matches:
        result['Print Mag'] = match  # Значение увеличения печати
        break
    # Извлечение значения "Direct Mag"
    pattern = r"Direct Mag:\s*(.+?)x\b"
    matches = re.findall(pattern, text, re.DOTALL)
    result['Direct Mag'] = None
    for match in matches:
        result['Direct Mag'] = match  # Значение прямого увеличения
        break
    # Извлечение нанометровых значений
    pattern = r"\b\d+\.?\d*\s*nm\b"
    matches = re.findall(pattern, text, re.IGNORECASE)
    result['NM'] = None
    for match in matches:
        result['NM'] = match  # Нанометровое значение
        break
    # Извлечение высокого напряжения
    pattern = r"HV=(\d+\.?\d*)([mk]?V)"  # Группа: (число)(единица измерения)
    matches = re.findall(pattern, text, re.IGNORECASE)
    result['HV'] = None
    for match in matches:
        # Объединяем число и единицу измерения
        result['HV'] = ''.join(map(str, match))
        break
    # Сохраняем полный исходный текст
    result["Description"] = text
    return result


def save_to_file(image_path: str, exif_data: Dict[str, Dict] = None, ocr_data=None):
    """
    Сохраняет EXIF и OCR данные изображения в текстовый файл.
    Args:
        image_path: Полный путь к файлу изображения
        exif_data: Словарь с EXIF данными изображения
        ocr_data: Данные OCR распознавания
    Raises:
        Exception: Любые ошибки при работе с файловой системой или записи файла
                  перехватываются и логируются, но не пробрасываются выше.
    """
    try:
        # Логируем начало процесса сохранения
        logger.info(f"Начало сохранения файла: {image_path}")
        # Извлекаем базовое имя файла без расширения
        base_name = os.path.splitext(os.path.basename(image_path))[0]
        # Получаем директорию, где находится изображение
        dir_name = os.path.splitext(os.path.dirname(image_path))[0]
        # Формируем полный путь для текстового файла
        txt_filename = os.path.join(dir_name, base_name) + ".txt"
        # Открываем файл для записи с указанием кодировки
        with open(txt_filename, 'w', encoding='utf-8') as txt_file:
            # Блок обработки EXIF данных
            if exif_data is None:
                # Логируем предупреждение, если EXIF данные отсутствуют
                logger.warning(f"Нет данных для сохранения (exif_data) {image_path}")
            else:
                # Добавляем разделитель для визуального отделения EXIF данных
                txt_file.write("=" * 50 + "\n")
                # Итерируем по всем тегам EXIF данных
                for tag, value in exif_data.items():
                    # Записываем каждый тег и его значение в формате "тег: значение"
                    txt_file.write(f"{tag}: {value}\n")
                # Логируем успешное сохранение EXIF данных
                logger.info(f"Данные сохранены (exif) {image_path}")
            # Блок обработки OCR данных
            if ocr_data is None:
                # Логируем предупреждение, если OCR данные отсутствуют
                logger.warning(f"Нет данных для сохранения (ocr) {image_path}")
            else:
                # Добавляем разделитель для визуального отделения OCR данных
                txt_file.write("=" * 50 + "\n")
                # Итерируем по всем элементам OCR данных
                for tag, value in ocr_data.items():
                    # Записываем каждый элемент в формате "тег: значение"
                    txt_file.write(f"{tag}: {value}\n")
                # Логируем успешное сохранение OCR данных
                logger.info(f"Данные сохранены (ocr) {image_path}")
        # Файл автоматически закрывается при выходе из блока with
        # Логируем успешное завершение процесса
        logger.info(f"Конец сохранения файла: {image_path}")
    except Exception as e:
        logger.error(f"Критическая ошибка при обработке {image_path}: {str(e)}", exc_info=True)

def save_to_sqlite(session: Any, exif_data: Dict[str, Dict], ocr_text: Dict[str, Dict], mode: str = 'None', table_name: str = 'Images', column_name: str = 'path', db_path: str = SQLITE_DB_PATH) -> None:
    """
    Сохраняет EXIF и OCR данные изображения в текстовый файл.
    Args:
        session: Полный путь к файлу изображения
        exif_data: Словарь с EXIF данными изображения
        ocr_text: Словарь с данными OCR распознавания
        mode: Режим
        table_name: Наименование таблицы
        column_name: Наименование столбца
        db_path: Путь к базе данных
    Raises:
        Exception: Любые ошибки при работе с файловой системой или записи файла
                  перехватываются и логируются, но не пробрасываются выше.
    """
    try:
        # Если не создана, создаем таблицу метаданных
        create_table_metadata(session)
        cursor = session
        # Проверяем на корректность имя таблицы и столбца
        if not re.fullmatch(r'^\w+$', table_name):
            raise ValueError("Некорректное имя таблицы")
        if not re.fullmatch(r'^\w+$', column_name):
            raise ValueError("Некорректное имя столбца")
        # Проходимся по словарю с EXIF данными
        for file_path, metadata in exif_data.items():
            try:
                # Получаем наименование директории, где находится файла
                directory = str(Path(file_path).parent)
                # Проверяем в БД есть ли данные по пути изображения
                count = cursor.execute(text("SELECT COUNT(*) FROM Metadata WHERE name = :name"),
                                {'name': file_path}).first()[0]
                # Получаем код изображения по пути (директории)
                id_images = cursor.execute(text(f"SELECT min(id) FROM {table_name} WHERE {column_name} = :name"),
                               {'name': directory}).first()[0]
                # Если описания нет в таблице метаданных для этого изображения - добавляем, в противном случае, обновляем
                if count == 0 or mode == 'INSERT':
                    # Создаем словарь с параметрами
                    params = {
                        'id_images': id_images,
                        'name': file_path,
                        'create_date': metadata.get('Create date'),
                        'subfile_type': metadata.get('Image SubfileType'),
                        'image_width': metadata.get('Image ImageWidth'),
                        'image_length': metadata.get('Image ImageLength'),
                        'bits_per_sample': metadata.get('Image BitsPerSample'),
                        'compression': metadata.get('Image Compression'),
                        'photometric_interpretation': metadata.get('Image PhotometricInterpretation'),
                        'image_description': metadata.get('Image ImageDescription'),
                        'strip_offsets': metadata.get('Image StripOffsets'),
                        'samples_per_pixel': metadata.get('Image SamplesPerPixel'),
                        'rows_per_strip': metadata.get('Image RowsPerStrip'),
                        'strip_byte_counts': metadata.get('Image StripByteCounts'),
                        'x_resolution': metadata.get('Image XResolution'),
                        'y_resolution': metadata.get('Image YResolution'),
                        'resolution_unit': metadata.get('Image ResolutionUnit'),
                        'ocr_name': ocr_text.get(file_path, {}).get('Name'),
                        'ocr_date': ocr_text.get(file_path, {}).get('Create Date'),
                        'ocr_time': ocr_text.get(file_path, {}).get('Create Time'),
                        'ocr_print_mag': ocr_text.get(file_path, {}).get('Print Mag'),
                        'ocr_direct_mag': ocr_text.get(file_path, {}).get('Direct Mag'),
                        'ocr_nm': ocr_text.get(file_path, {}).get('NM'),
                        'ocr_hv': ocr_text.get(file_path, {}).get('HV'),
                        'ocr_metadata': json.dumps(ocr_text.get(file_path, {}).get('Description', {}),
                                                   ensure_ascii=False) if file_path in ocr_text else None
                    }
                    # Передаем список с одним словарем
                    cursor.execute(text('''
                        INSERT INTO Metadata 
                        (id_images, name, create_date, subfile_type, image_width, image_length, 
                         bits_per_sample, compression, photometric_interpretation, image_description, 
                         strip_offsets, samples_per_pixel, rows_per_strip, strip_byte_counts, 
                         x_resolution, y_resolution, resolution_unit, ocr_name, ocr_date, ocr_time, 
                         ocr_print_mag, ocr_direct_mag, ocr_nm, ocr_hv, ocr_metadata)
                        VALUES 
                        (:id_images, :name, :create_date, :subfile_type, :image_width, :image_length, 
                         :bits_per_sample, :compression, :photometric_interpretation, :image_description, 
                         :strip_offsets, :samples_per_pixel, :rows_per_strip, :strip_byte_counts, 
                         :x_resolution, :y_resolution, :resolution_unit, :ocr_name, :ocr_date, :ocr_time, 
                         :ocr_print_mag, :ocr_direct_mag, :ocr_nm, :ocr_hv, :ocr_metadata)
                    '''), [params])
                if count == 1:
                    # Для обновления получем код строки метаданных, обновляем
                    id_metadata = cursor.execute(text(f"SELECT min(id) FROM Metadata WHERE name = :name"),
                                   {'name': file_path}).first()[0]
                    cursor.execute(text('''
                        UPDATE Metadata 
                        SET
                          create_date = :create_date,
                          subfile_type = :subfile_type,
                          image_width = :image_width,
                          image_length = :image_length,
                          bits_per_sample = :bits_per_sample,
                          compression = :compression,
                          photometric_interpretation = :photometric_interpretation,
                          image_description = :image_description,
                          strip_offsets = :strip_offsets,
                          samples_per_pixel = :samples_per_pixel,
                          rows_per_strip = :rows_per_strip,
                          strip_byte_counts = :strip_byte_counts,
                          x_resolution = :x_resolution,
                          y_resolution = :y_resolution,
                          resolution_unit = :resolution_unit,
                          ocr_name = :ocr_name,
                          ocr_date = :ocr_date,
                          ocr_time = :ocr_time,
                          ocr_print_mag = :ocr_print_mag,
                          ocr_direct_mag = :ocr_direct_mag,
                          ocr_nm = :ocr_nm,
                          ocr_hv = :ocr_hv,
                          ocr_metadata = :ocr_metadata
                        WHERE id = :id
                    '''), {
                        'create_date': metadata.get('Create date'),
                        'subfile_type': metadata.get('Image SubfileType'),
                        'image_width': metadata.get('Image ImageWidth'),
                        'image_length': metadata.get('Image ImageLength'),
                        'bits_per_sample': metadata.get('Image BitsPerSample'),
                        'compression': metadata.get('Image Compression'),
                        'photometric_interpretation': metadata.get('Image PhotometricInterpretation'),
                        'image_description': metadata.get('Image ImageDescription'),
                        'strip_offsets': metadata.get('Image StripOffsets'),
                        'samples_per_pixel': metadata.get('Image SamplesPerPixel'),
                        'rows_per_strip': metadata.get('Image RowsPerStrip'),
                        'strip_byte_counts': metadata.get('Image StripByteCounts'),
                        'x_resolution': metadata.get('Image XResolution'),
                        'y_resolution': metadata.get('Image YResolution'),
                        'resolution_unit': metadata.get('Image ResolutionUnit'),
                        'ocr_name': ocr_text.get(file_path, {}).get('Name'),
                        'ocr_date': ocr_text.get(file_path, {}).get('Create Date'),
                        'ocr_time': ocr_text.get(file_path, {}).get('Create Time'),
                        'ocr_print_mag': ocr_text.get(file_path, {}).get('Print Mag'),
                        'ocr_direct_mag': ocr_text.get(file_path, {}).get('Direct Mag'),
                        'ocr_nm': ocr_text.get(file_path, {}).get('NM'),
                        'ocr_hv': ocr_text.get(file_path, {}).get('HV'),
                        'ocr_metadata': json.dumps(ocr_text.get(file_path, {}).get('Description', {}),
                                                   ensure_ascii=False) if file_path in ocr_text else None,
                        'id': id_metadata
                    })
            except sqlite3.Error as e:
                sql_logger.error(f"Ошибка при сохранении {file_path} в SQLite: {str(e)}")
        session.commit()
        sql_logger.info(f"Данные сохранены в SQLite: {db_path}")
        session.close()
    except Exception as e:
        sql_logger.critical(f"Ошибка при работе с SQLite: {str(e)}", exc_info=True)


# Метаданные создания файла
#create_date # Дата и время создания файла
#subfile_type # Тип подфайла (если применимо)
# Основные характеристики изображения
# image_width # Ширина изображения в пикселях
# image_length # Высота изображения в пикселях
# bits_per_sample # Глубина цвета (бит на sample)
# compression # Алгоритм сжатия изображения
# photometric_interpretation # Цветовая модель (RGB, Grayscale, etc)
# Описание и идентификация
# image_description     # Текстовое описание изображения
# Структура данных изображения
# strip_offsets # Смещения полос данных (для TIFF)
# samples_per_pixel # Количество каналов (например, 3 для RGB)
# rows_per_strip # Количество строк на полосу
# strip_byte_counts # Размеры полос в байтах
# Разрешение и физические размеры
# x_resolution # Горизонтальное разрешение (DPI/DPCM)
# y_resolution # Вертикальное разрешение (DPI/DPCM)
# resolution_unit # Единицы измерения разрешения
# OCR (Optical Character Recognition) метаданные
# ocr_name # Название/идентификатор OCR системы
# ocr_date # Дата выполнения OCR
# ocr_time # Время выполнения OCR
# ocr_print_mag # Увеличение при печати для OCR
# ocr_direct_mag # Прямое увеличение для OCR
# ocr_nm
# ocr_hv
# ocr_metadata # Дополнительные метаданные OCR в формате JSON

def create_table_metadata(session):
    """ Создание таблицы метаданных.
    Args:
        session: Открытая сессия через менеджер
    """
    create_table_sql = """
    CREATE TABLE IF NOT EXISTS Metadata (
            id INTEGER PRIMARY KEY, 
            id_images INTEGER NOT NULL,
            name TEXT NOT NULL,
            create_date TEXT,
            subfile_type TEXT,
            image_width TEXT,
            image_length TEXT,
            bits_per_sample TEXT,
            compression TEXT,
            photometric_interpretation TEXT,
            image_description TEXT,
            strip_offsets TEXT,
            samples_per_pixel TEXT,
            rows_per_strip TEXT,
            strip_byte_counts TEXT,
            x_resolution TEXT,
            y_resolution TEXT,
            resolution_unit TEXT,
            ocr_name TEXT,
            ocr_date TEXT,
            ocr_time TEXT,
            ocr_print_mag TEXT,
            ocr_direct_mag TEXT,
            ocr_nm TEXT,
            ocr_hv TEXT,
            ocr_metadata TEXT
        )
    """
    session.execute(text(create_table_sql))








