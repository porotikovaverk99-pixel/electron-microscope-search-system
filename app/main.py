from database.session import init_db, health_check
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from config import Config
from metadata.metadata import process_image
from importfromfile.importfromfile import ExcelToSQLiteProcessor

db = SQLAlchemy()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    print("Инициализация базы данных...")
    db.init_app(app)

    with app.app_context():
        init_db()
        if health_check():
            print("Проверка БД: успешно")
        else:
            print("Проверка БД: ошибка")
            exit(1)

    from app.routes import bp
    app.register_blueprint(bp)

    return app


if __name__ == '__main__':
    app = create_app()
    #process_image("/home/dasha/Desktop/pr2196/Данные/6T35_006.tif")
    processor = ExcelToSQLiteProcessor(
        excel_path = 'C:/Users/Вероника/ReactFolder/ipc/tests/Тест.xlsx'
    )
    processor.process_all_sheets()
    #app.run(debug=True)