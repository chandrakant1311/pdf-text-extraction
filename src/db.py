from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, func
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from src.config import settings


class Base(DeclarativeBase):
    pass


class CompanyDataModel(Base):
    __tablename__ = "company_data"

    id = Column(Integer, primary_key=True, autoincrement=True)
    pdf_filename = Column(String(512), nullable=False, index=True)
    company_name = Column(String(512), nullable=False)
    about_us = Column(Text, nullable=False)
    nse_link = Column(String(1024), nullable=True)
    bse_link = Column(String(1024), nullable=True)
    official_website = Column(String(1024), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class ProcessedFileModel(Base):
    __tablename__ = "processed_files"

    id = Column(Integer, primary_key=True, autoincrement=True)
    filename = Column(String(512), nullable=False, unique=True)
    file_hash = Column(String(64), nullable=False)
    processed_at = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(String(32), nullable=False, default="success")
    error_message = Column(Text, nullable=True)


engine = create_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)


def init_db():
    Base.metadata.create_all(engine)


def get_session():
    return SessionLocal()
