from exportinfile.exportinfile import export_sqlite_to_excel
from importfromfile.importfromfile import import_excel_to_db
from database.session import DatabaseManager
from metadata.metadata import process_database
from verification.verification import verification_paths

import configparser

# Создаем объект конфигурации
config = configparser.ConfigParser()

# Чтение конфигурации
config.read('config.ini')

if __name__ == '__main__':
    db_manager = DatabaseManager()
    try:
        db_manager.initialize_database()

        verification_paths(db_manager, config['images']['name_table'], config['images']['name_path'])

    except Exception as e:
        print(f"Ошибка при работе с БД: {e}")