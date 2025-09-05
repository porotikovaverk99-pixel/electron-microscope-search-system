from sqlalchemy import (
    Column, Integer, Text, ForeignKey
)
from sqlalchemy.orm import relationship
from .session import Base

class ViewingSessions(Base):
    __tablename__ = "ViewingSessions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True, name="id",
                comment="Уникальный идентификатор")
    id_block = Column(Integer, ForeignKey('Block.id'), name="id_block", comment="Идентификатор лаборатории")
    date_viewing = Column(Text, name="date_viewing", comment="дата просмотра")

    block = relationship("Block", back_populates="id")

    def __repr__(self):
        return f"<ViewingSessions(id={self.id}, id_block={self.id_block}, date_viewing={self.date_viewing})>"

class Fixative(Base):
    __tablename__ = "Fixative"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True, name="id",
                comment="Уникальный идентификатор")
    name = Column(Text, name="name", comment="Наименование фиксатора")
    create_data = Column(Text, name="create_date", comment="Дата создания")
    delete_date = Column(Text, name="delete_date", comment="Дата удаления")

    block = relationship("Block", back_populates="id_fixative", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Fixative(id={self.id}, name={self.name}, create_data={self.create_data}, delete_date={self.delete_date})>"

class Resin(Base):
    __tablename__ = "Resin"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True, name="id",
                comment="Уникальный идентификатор")
    name = Column(Text, name="name", comment="Наименование смолы")
    create_data = Column(Text, name="create_date", comment="Дата создания")
    delete_date = Column(Text, name="delete_date", comment="Дата удаления")

    block = relationship("Block", back_populates="id_resin", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Resin(id={self.id}, name={self.name}, create_data={self.create_data}, delete_date={self.delete_date})>"

class Topic(Base):
    __tablename__ = "Topic"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True, name="id",
                comment="Уникальный идентификатор")
    name = Column(Text, name="name", comment="Наименование темы")
    create_data = Column(Text, name="create_date", comment="Дата создания")
    delete_date = Column(Text, name="delete_date", comment="Дата удаления")

    block = relationship("Block", back_populates="id_topic", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Topic(id={self.id}, name={self.name}, create_data={self.create_data}, delete_date={self.delete_date})>"

class Block(Base):
    __tablename__ = "Block"

    id = Column(Integer, primary_key=True, index=True, name="id",
                comment="Уникальный идентификатор")
    id_laboratory = Column(Integer, ForeignKey('Laboratory.id'), nullable=True, name="id_laboratory", comment="Идентификатор лаборатории")
    id_fixative = Column(Integer, ForeignKey('Fixative.id'), nullable=True, name="id_fixative", comment="Идентификатор фиксатора")
    id_resin = Column(Integer, ForeignKey('Resin.id'), nullable=False, name="id_resin", comment="Идентификатор смолы")
    id_topic = Column(Integer, ForeignKey('Topic.id'), nullable=False, name="id_topic", comment="Идентификатор темы")
    create_date = Column(Text, nullable=True, name="create_date", comment="Дата создания образца")
    describe = Column(Text, nullable=True, name="describe", comment="Описание образца")

    laboratory = relationship("Laboratory", back_populates="id")
    images = relationship("Images", back_populates="id", cascade="all, delete-orphan")
    fixative = relationship("Fixative", back_populates="id")
    resin = relationship("Resin", back_populates="id")
    topic = relationship("Topic", back_populates="id")
    viewing_sessions = relationship("ViewingSessions", back_populates="id_block", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Block(id={self.id}, create_date={self.create_date}, describe={self.describe})>"

class Images(Base):
    __tablename__ = "Images"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True, name="id", comment="Уникальный идентификатор")
    id_block = Column(Integer, ForeignKey('Block.id'), nullable=True, name="id_block", comment="Идентификатор блока")
    create_date = Column(Text, nullable=True, name="create_date", comment="Дата создания изображения")
    path = Column(Text,  nullable=False, name="path", comment="Расположение файла")
    id_worker = Column(Integer, ForeignKey('Worker.id'), nullable=True, name="id_worker", comment="Идентификатор сотрудника")
    describe = Column(Text, nullable=True, name="describe", comment="Описание изображения")
    indicator_defect = Column(Text, nullable=True, name="indicator_defect", comment="Индикатор наличия дефекта")
    subfile_type = Column(Text, nullable=True)
    image_width = Column(Text,  nullable=True)
    image_length = Column(Text, nullable=True)
    bits_per_sample = Column(Text, nullable=True)
    compression = Column(Text, nullable=True)
    photometric_interpretation = Column(Text, nullable=True)
    image_description = Column(Text, nullable=True)
    resolution_unit = Column(Text, nullable=True)
    strip_offsets = Column(Text, nullable=True)
    samples_per_pixel = Column(Text,  nullable=True)
    rows_per_strip = Column(Text, nullable=True)
    strip_byte_counts = Column(Text, nullable=True)
    x_resolution = Column(Text,  nullable=True)
    y_resolution = Column(Text,  nullable=True)
    ocr_name =  Column(Text, nullable=True)
    ocr_date = Column(Text, nullable=True)
    orc_print_mag = Column(Text, nullable=True)
    ocr_metadata = Column(Text, nullable=True)

    list_of_images = relationship("ListOfImages", back_populates="id_images", cascade="all, delete-orphan")
    block = relationship("Block", back_populates="id")
    worker = relationship("Worker", back_populates="id")

    def __repr__(self):
        return f"<Images(id={self.id}, id_block={self.id_block})>"

class ListOfImages(Base):
    """Модель пользователя с комплексным логированием"""
    __tablename__ = "ListOfImages"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True, name="id", comment="Уникальный идентификатор")
    id_report_section = Column(Integer, ForeignKey('ReportSection.id'), name="id_report_section", comment="Идентификатор раздела отчета")
    id_images = Column(Integer, ForeignKey('Images.id'), name="id_image", comment="Идентификатор изображения")

    report_section = relationship("ReportSection", back_populates="id")
    images = relationship("Images", back_populates="id")

    def __repr__(self):
        return f"<Images(id={self.id}, id_report_section={self.id_report_section}, id_images={self.id_images})>"

class ReportSection(Base):
    """Модель пользователя с комплексным логированием"""
    __tablename__ = "ReportSection"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True, name="id",
                comment="Уникальный идентификатор")
    id_report = Column(Integer, ForeignKey('Report.id'), name = "id_report", comment="Идентификатор отчета")
    name = Column(Text, name="name", comment="Наименование раздела отчета")
    research_method = Column(Text, name="research_method", comment="Методы исследования в разделе отчета")
    purpose = Column(Text, name="purpose", comment="Цель исследования в разделе отчета")
    results = Column(Text, name="results", comment="Результаты в разделе отчета")
    conclusion = Column(Text, name="conclusion", comment="Заключение в разделе отчета")

    list_of_images = relationship("ListOfImages", back_populates="id_report_section", cascade="all, delete-orphan")
    report = relationship("Report", back_populates="id")

    def __repr__(self):
        return f"<ReportSection(id={self.id}, id_report={self.id_report}, name={self.name})>"

class Report(Base):
    """Модель пользователя с комплексным логированием"""
    __tablename__ = "Report"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True, name="id",
                comment="Уникальный идентификатор")
    name = Column(Text, name="name", comment="Наименование отчета")
    create_date = Column(Text, name="create_date", comment="Дата создания отчета")
    id_laboratory = Column(Integer, ForeignKey('Laboratory.id'), name="id_laboratory", comment="Идентификатор лаборатории")

    report_section = relationship("ReportSection", back_populates="id_report", cascade="all, delete-orphan")
    participants_of_report = relationship("ParticipantsOfReport", back_populates="id_report", cascade="all, delete-orphan")
    laboratory = relationship("Laboratory", back_populates="id")

    def __repr__(self):
        return f"<ReportSection(id={self.id}, create_date={self.create_date}, name={self.name}, id_laboratory={self.laboratory})>"

class ParticipantsOfReport(Base):
    __tablename__ = "ParticipantsOfReport"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True, name="id",
                comment="Уникальный идентификатор")
    id_report = Column(Integer,  ForeignKey('Report.id'),name="id_report", comment="Идентификатор отчета")
    id_worker = Column(Integer, ForeignKey('Worker.id'), nullable=True, name="id_worker", comment="Идентификатор сотрудника")

    report = relationship("Report", back_populates="id")
    worker = relationship("Worker", back_populates="id")

    def __repr__(self):
        return f"<ParticipantsOfReport(id={self.id}, id_report={self.id_report}, id_worker={self.id_worker}, id_laboratory={self.laboratory})>"

class Laboratory(Base):
    __tablename__ = "Laboratory"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True, name="id",
                comment="Уникальный идентификатор")
    id_head_of_laboratory = Column(Integer, nullable=True, name="id_head_laboratory", comment="Идентификатор заведующего лаборатории")
    name = Column(Text, name="name", comment="Наименование лаборатории")

    report = relationship("Report", back_populates="id_laboratory", cascade="all, delete-orphan")
    list_of_worker_in_laboratory = relationship("List0fWorkerInLaboratory", back_populates="id_laboratory", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Laboratory(id={self.id}, id_head_of_laboratory={self.id_head_of_laboratory}, name={self.name})>"

class List0fWorkerInLaboratory(Base):
    __tablename__ = "List0fWorkerInLaboratory"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True, name="id",
                comment="Уникальный идентификатор")
    id_worker = Column(Integer, ForeignKey('Worker.id'), nullable=True, name="id_worker", comment="Идентификатор сотрудника")
    id_laboratory = Column(Integer, ForeignKey('Laboratory.id'), name="id_laboratory", comment="Идентификатор лаборатории")

    laboratory = relationship("Laboratory", back_populates="id")
    worker = relationship("Worker", back_populates="id")

    def __repr__(self):
        return f"<List0fWorkerInLaboratory(id={self.id}, id_worker={self.id_worker}, id_laboratory={self.id_laboratory})>"

class Worker(Base):
    __tablename__ = "Worker"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True, name="id",
                comment="Уникальный идентификатор")
    surname = Column(Text, nullable=True, name="surname", comment="фамилия сотрудника")
    name = Column(Text, nullable=True, name="name", comment="Имя сотрудника")
    second_name = Column(Text, nullable=True, name="second_name", comment="Отчество сотрудника")
    id_position = Column(Integer, ForeignKey('Position.id'), name="id_position", comment="Идентификатор должности")

    list_of_worker_in_laboratory = relationship("List0fWorkerInLaboratory", back_populates="id_worker", cascade="all, delete-orphan")
    participants_of_report = relationship("ParticipantsOfReport", back_populates="id_worker", cascade="all, delete-orphan")
    images = relationship("Images", back_populates="id_worker")

    def __repr__(self):
        return f"<Worker(id={self.id}, surname={self.surname}, name={self.name}, second_name={self.second_name}, id_positions={self.id_positions})>"

class Position(Base):
    __tablename__ = "Position"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True, name="id",
                comment="Уникальный идентификатор")
    name = Column(Text, name="name", comment="Имя сотрудника")
    create_data = Column(Text, name="create_date", comment="Дата создания")
    delete_date = Column(Text, name="delete_date", comment="Дата удаления")

    worker = relationship("Worker", back_populates="id_positions", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Position(id={self.id}, name={self.name})>"


