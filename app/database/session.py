from contextlib import contextmanager
import os
from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.utils.logger import sql_logger
from sqlalchemy import text

# Переменная с путем к текущей директории
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# Добавление к текущей переменной каталога, в котором будет храниться база данных
DB_DIR = os.path.join(BASE_DIR, "database")
# Добавление наименования базы данных
SQLITE_DB_PATH = os.path.join(DB_DIR, "system.sqlite")
# URL адрес базы данных
SQLITE_URL = f"sqlite:///{SQLITE_DB_PATH}"

# Создание базового класса для декларативного определения моделей SQLAlchemy
# Все модели наследуются от этого класса для автоматического определения структуры таблиц
Base = declarative_base()

class DatabaseManager:
    """Менеджер для работы с базой данных SQLite.
    Отвечает за инициализацию подключения, создание структуры БД
    и управление сессиями работы с базой данных.
    """
    def __init__(self):
        """Инициализация менеджера базы данных."""
        # Путь к файлу базы данных SQLite
        self.db_path = SQLITE_DB_PATH
        # Движок SQLAlchemy для взаимодействия с БД
        self.engine = None
        # Фабрика сессий для работы с БД
        self.Session = None
        # Директория, где расположен файл БД
        self.DB_DIR = os.path.dirname(self.db_path)
        # Ссылка на движок для совместимости (используется в некоторых контекстах)
        self._bind = None

    @property
    def bind(self):
        """Свойство для совместимости, возвращает engine."""
        return self.engine  # Всегда возвращаем актуальный engine

    def initialize_connection(self):
        """Инициализирует подключение к базе данных.
        Returns:
            bool: True если подключение успешно установлено
        Raises:
            Exception: если произошла ошибка при подключении
        """
        try:
            # Создаем директорию для БД, если она не существует
            os.makedirs(self.DB_DIR, exist_ok=True)

            # Создаем движок для работы с SQLite базой данных
            self.engine = create_engine(
                f'sqlite:///{self.db_path}',  # URL подключения к SQLite
                connect_args={'check_same_thread': False},  # Разрешаем использование из разных потоков
                poolclass=None,  # Не используем пул соединений
                echo=False  # Отключаем вывод SQL-запросов в консоль
            )

            # Создаем фабрику сессий с настройками
            self.Session = sessionmaker(
                bind=self.engine,  # Привязываем к созданному движку
                autocommit=False,  # Отключаем авто-коммит
                autoflush=False  # Отключаем авто-сброс
            )
            return True

        except Exception as e:
            # Логируем критическую ошибку подключения с деталями
            sql_logger.critical("Ошибка инициализации подключения", extra={
                "error": str(e),  # Текст ошибки
                "error_type": type(e).__name__,  # Тип ошибки
                "db_path": self.db_path  # Путь к БД для диагностики
            })
            raise  # Пробрасываем исключение дальше

    def initialize_database(self):
        """ Создает структуру таблиц в базе данных на основе моделей.
        Returns:
            bool: True если структура БД успешно создана
        Raises:
            Exception: если произошла ошибка при создании структуры
        """
        # Если движок не инициализирован, сначала устанавливаем подключение
        if not self.engine:
            self.initialize_connection()

        try:
            # Засекаем время начала создания структуры для мониторинга производительности
            start_time = datetime.now()
            # Создаем все таблицы, определенные в моделях, наследованных от Base
            Base.metadata.create_all(bind=self.engine)
            # Логируем успешное создание структуры БД
            sql_logger.info("Структура БД успешно инициализирована", extra={
                "tables": list(Base.metadata.tables.keys()),  # Список созданных таблиц
                "duration": (datetime.now() - start_time).total_seconds(),  # Время выполнения
                "db_path": self.db_path,  # Путь к БД
                "db_size": os.path.getsize(self.db_path) if os.path.exists(self.db_path) else 0  # Размер файла БД
            })
            return True

        except Exception as e:
            # Логируем критическую ошибку создания структуры БД
            sql_logger.critical("Ошибка инициализации БД", extra={
                "error": str(e),
                "error_type": type(e).__name__,
                "db_path": self.db_path
            })
            raise

    @contextmanager
    def session_scope(self):
        """Контекстный менеджер для работы с сессией БД.
        Обеспечивает автоматическое управление транзакциями:
        - Автоматический коммит при успешном выполнении
        - Rollback при возникновении исключения
        - Автоматическое закрытие сессии

        Yields:
            Session: Объект сессии для работы с БД
        """
        # Создаем новую сессию
        session = self.Session()
        try:
            # Предоставляем сессию для использования в блоке with
            yield session
            # Если исключений не было, фиксируем изменения
            session.commit()
        except Exception as e:
            # При ошибке откатываем транзакцию
            session.rollback()
            # Логируем ошибку транзакции
            sql_logger.error("Ошибка в транзакции", extra={
                "error": str(e),
                "error_type": type(e).__name__
            })
            raise  # Пробрасываем исключение дальше
        finally:
            # Всегда закрываем сессию, даже при ошибке
            session.close()

    def _create_error_context(self, error: Exception) -> dict:
        """Создает контекст для логирования ошибок."""
        return {
            "error": str(error),
            "error_type": type(error).__name__,
            "db_path": self.db_path,
            "db_size": self._get_db_size(),
            "timestamp": datetime.now().isoformat()
        }

    def _create_success_context(self, execution_time: float) -> dict:
        """Создает контекст для логирования успешных операций."""
        return {
            "tables": list(Base.metadata.tables.keys()),
            "duration": round(execution_time, 3),
            "db_path": self.db_path,
            "db_size": self._get_db_size(),
            "timestamp": datetime.now().isoformat()
        }

    def _get_db_size(self) -> int:
        """Возвращает размер файла БД в байтах."""
        try:
            return os.path.getsize(self.db_path) if os.path.exists(self.db_path) else 0
        except OSError:
            return 0

    def health_check(self) -> bool:
        """Проверяет доступность и работоспособность БД."""
        try:
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return True
        except Exception as e:
            sql_logger.warning("Health check failed",
                               extra=self._create_error_context(e))
            return False