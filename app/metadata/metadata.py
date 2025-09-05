import os
import json
from typing import Dict, Any
import exifread
import sqlite3
from app.utils.logger import logger, sql_logger
import easyocr
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB_DIR = os.path.join(BASE_DIR, "database")
SQLITE_DB_PATH = os.path.join(DB_DIR, "system.sqlite")

# режим работы добавить модуля (поступающий на вход)

def get_exif_exifread(file_path: str) -> Dict[str, Any]:
    try:
        with open(file_path, 'rb') as f:
            tags = exifread.process_file(f, details=False)
            logger.info(f"Успешно извлечены EXIF-данные (exifread) из {file_path}")
            f.close()
            result = {}
            for tag, value in tags.items():
                if 'Image ImageDescription' in tag:
                    lines = str(value).split('\r')
                    result['System'] = lines[0]
                    result['Create date'] = datetime.strptime(lines[1] + " " + lines[2], "%d/%m/%Y %H:%M")
                    str_value = " ".join(str(x) for x in lines[3:] if x != "" and x is not None)
                else:
                    str_value = str(value)
                result[tag] = str_value
            return result
    except Exception as e:
        logger.error(f"Ошибка при обработке {file_path} (exifread): {str(e)}", exc_info=True)
        return {}

def parse_metadata_easyocr(value: list[Any]) -> dict[Any, Any]:
    return {'Naming': value[0], 'Print Mag': value[2] + " " + value[3], "Create Date" : datetime.strptime(value[5], "%H.%M %d/%m/%Y"), "Description" : " ".join(str(x) for x in value[5:] if x != "" and x is not None)}


def get_easyocr(file_path: str) -> dict[Any, Any] | None | Any:
    try:
        reader = easyocr.Reader(['ru', 'en'])
        value = reader.readtext(file_path, detail=0)
        if not value:
            logger.warning(f"Текст на изображении {file_path} не найден (easyocr)")
            return None
        else:
            logger.info(f"Текст на изображении {file_path} найден (easyocr)")
            value = parse_metadata_easyocr(value)
            return value
    except Exception as e:
        logger.error(f"Ошибка при обработке {file_path} (easyocr): {str(e)}", exc_info=True)
        return {}

def save_to_file(image_path: str, exif_data: Dict[str, Dict] = None, ocr_data = None):
    try:
        logger.info(f"Начало сохранения файла: {image_path}")
        base_name = os.path.splitext(os.path.basename(image_path))[0]
        dir_name = os.path.splitext(os.path.dirname(image_path))[0]
        txt_filename = os.path.join(dir_name, base_name)+".txt"
        with open(txt_filename, 'w', encoding='utf-8') as txt_file:
            if exif_data is None:
                logger.warning(f"Нет данных для сохранения (exif_data) {image_path}")
            else:
                txt_file.write("=" * 50 + "\n")
                for tag, value in exif_data.items():
                    txt_file.write(f"{tag}: {value}\n")
                logger.info(f"Данные сохранены (exif) {image_path}")
            if ocr_data is None:
                logger.warning(f"Нет данных для сохранения (ocr) {image_path}")
            else:
                txt_file.write("=" * 50 + "\n")
                for tag, value in ocr_data.items():
                    txt_file.write(f"{tag}: {value}\n")
                logger.info(f"Данные сохранены (ocr) {image_path}")
        txt_file.close()
        logger.info(f"Конец сохранения файла: {image_path}")
    except Exception as e:
        logger.error(f"Критическая ошибка при обработке {image_path}: {str(e)}", exc_info=True)

def save_to_sqlite(exif_data: Dict[str, Dict], ocr_text: Dict[str, Dict], mode: str = 'None', db_path: str = SQLITE_DB_PATH) -> None:
    try:
        # добавить проверку на существование уже файла в базе данных -> обновление
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        for file_path, metadata in exif_data.items():
            try:
                cursor.execute(f"SELECT COUNT(*) FROM Images WHERE path = ?",
                               (file_path,))
                count = cursor.fetchone()[0]
                if count == 0 or mode == 'INSERT':
                    cursor.execute('''
                INSERT INTO Images (id_block, create_date, path, id_worker, describe, indicator_defect, subfile_type, image_width, image_length, bits_per_sample, compression, photometric_interpretation, image_description, strip_offsets, samples_per_pixel, rows_per_strip, strip_byte_counts, x_resolution, y_resolution, resolution_unit, ocr_name,
                ocr_date,
                orc_print_mag, ocr_metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (None, metadata['Create date'], file_path, None, None, None, metadata['Image SubfileType'], metadata['Image ImageWidth'], metadata['Image ImageLength'], metadata['Image BitsPerSample'], metadata['Image Compression'], metadata['Image PhotometricInterpretation'], metadata['Image ImageDescription'], metadata['Image StripOffsets'], metadata['Image SamplesPerPixel'], metadata['Image RowsPerStrip'], metadata['Image StripByteCounts'], metadata['Image XResolution'], metadata['Image YResolution'], metadata['Image ResolutionUnit'], ocr_text[file_path]['Naming'], ocr_text[file_path]['Print Mag'], ocr_text[file_path]['Create Date'], json.dumps(ocr_text[file_path]['Description'], ensure_ascii=False)))
                if count == 1 or mode == 'UPDATE':
                    cursor.execute("""
                            UPDATE Images 
                            SET id_block = ?,
                                create_date = ?,
                                path = ?,
                                id_worker = ?, 
                                describe = ?, 
                                indicator_defect = ?,
                                subfile_type = ?,
                                image_width = ?,
                                image_length = ?,
                                bits_per_sample = ?,
                                compression = ?,
                                photometric_interpretation = ?,
                                image_description = ?,
                                strip_offsets = ?,
                                samples_per_pixel = ?,
                                rows_per_strip = ?,
                                strip_byte_counts = ?,
                                x_resolution = ?,
                                y_resolution = ?,
                                resolution_unit = ?,
                                ocr_name = ?,
                                ocr_date = ?,
                                orc_print_mag = ?,
                                ocr_metadata = ?
                            WHERE path = ?
                        """, (None, metadata['Create date'], file_path, None, None, None, metadata['Image SubfileType'], metadata['Image ImageWidth'], metadata['Image ImageLength'], metadata['Image BitsPerSample'], metadata['Image Compression'], metadata['Image PhotometricInterpretation'], metadata['Image ImageDescription'], metadata['Image StripOffsets'], metadata['Image SamplesPerPixel'], metadata['Image RowsPerStrip'], metadata['Image StripByteCounts'], metadata['Image XResolution'], metadata['Image YResolution'], metadata['Image ResolutionUnit'], ocr_text[file_path]['Naming'], ocr_text[file_path]['Print Mag'], ocr_text[file_path]['Create Date'], json.dumps(ocr_text[file_path]['Description']), file_path))

                    cursor.execute("SELECT * FROM Images;")
                    rows = cursor.fetchall()

                    print("Данные в таблице 'Images':")
                    for row in rows:
                        print(row)

            except sqlite3.Error as e:
                sql_logger.error(f"Ошибка при сохранении {file_path} в SQLite: {str(e)}")

        conn.commit()
        sql_logger.info(f"Данные сохранены в SQLite: {db_path}")
    except Exception as e:
        sql_logger.critical(f"Ошибка при работе с SQLite: {str(e)}", exc_info=True)
    finally:
        if conn is not None:
            conn.close()


def process_folder(folder_path: str, mode: str = 'None') -> None:
    if not os.path.exists(folder_path):
        logger.error(f"Папка не найдена: {folder_path}")
        return
    metadata = {}
    text = {}
    total_files = 0
    processed_files = 0
    logger.info(f"Начало обработки папки: {folder_path}")
    for root, _, files in os.walk(folder_path):
        for file in files:
            file_path = os.path.join(root, file)
            total_files += 1
            try:
                if file_path.lower().endswith(('.tiff', '.jpg', '.png')):
                    logger.info(f"Файл нужного типа {file_path}")
                else:
                    logger.error(f"Файл не нужного типа {file_path}")
                    continue
                exif_data = get_exif_exifread(file_path)
                ocr_data = get_easyocr(file_path)
                if exif_data or ocr_data:
                    metadata[file_path] = exif_data
                    text[file_path] = ocr_data
                    save_to_file(file_path, metadata[file_path], text[file_path])
                    processed_files += 1
                else:
                    logger.warning(f"Нет метаданных exif или ocr_data в файла {file_path}")
            except Exception as e:
                logger.error(f"Критическая ошибка при обработке {file_path}: {str(e)}", exc_info=True)
    logger.info(f"Обработано файлов: {processed_files}/{total_files}")
    save_to_sqlite(metadata, text, mode)

def process_image(image_path: str, mode: str = 'None') -> None:
    if not os.path.exists(image_path):
        logger.error(f"Изображение не найдено: {image_path}")
        return
    metadata = {}
    text = {}
    logger.info(f"Начало обработки изображения: {image_path}")
    try:
        if image_path.lower().endswith(('.tif', '.jpg', '.png')):
            logger.info(f"Файл нужного типа {image_path}")

        else:
            logger.error(f"Файл не нужного типа {image_path}")
            return
        exif_data = get_exif_exifread(image_path)
        ocr_data = get_easyocr(image_path)
        if exif_data or ocr_data:
            metadata[image_path] = exif_data
            text[image_path] = ocr_data
        else:
            logger.warning(f"Нет метаданных exif или ocr_data в файле {image_path}")
        save_to_file(image_path, metadata[image_path], text[image_path])
    except Exception as e:
        logger.error(f"Критическая ошибка при обработке {image_path}: {str(e)}", exc_info=True)
    save_to_sqlite(metadata, text, mode)