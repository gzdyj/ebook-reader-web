"""SQLAlchemy 数据模型 — 匹配 Electron 数据库 schema"""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, Text, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship
from app.database import Base


def generate_uuid() -> str:
    return str(uuid.uuid4())


def now_iso() -> str:
    return datetime.now().isoformat()


class Book(Base):
    __tablename__ = "books"

    id = Column(String, primary_key=True, default=generate_uuid)
    title = Column(String, nullable=False)
    author = Column(String, default="未知作者")
    cover = Column(Text, nullable=True)
    format = Column(String, nullable=False)
    file_path = Column(String, nullable=False, unique=True)
    file_size = Column(Integer, default=0)
    category_id = Column(String, ForeignKey("categories.id", ondelete="SET NULL"), nullable=True)
    description = Column(Text, nullable=True)
    created_at = Column(String, nullable=False, default=now_iso)
    updated_at = Column(String, nullable=False, default=now_iso)
    last_read_at = Column(String, nullable=True)
    current_chapter_index = Column(Integer, default=0)
    current_chapter_title = Column(String, default="")
    current_offset = Column(String, default="")
    current_percentage = Column(Float, default=0.0)
    progress = Column(Float, default=0.0)

    __table_args__ = (
        CheckConstraint("progress >= 0 AND progress <= 100", name="ck_book_progress"),
        CheckConstraint("format IN ('pdf','epub','txt')", name="ck_book_format"),
    )


class Category(Base):
    __tablename__ = "categories"

    id = Column(String, primary_key=True, default=generate_uuid)
    name = Column(String, nullable=False, unique=True)
    description = Column(Text, nullable=True)
    color = Column(String, default="#1890ff")
    sort_order = Column(Integer, default=0)
    created_at = Column(String, nullable=False, default=now_iso)


class Bookmark(Base):
    __tablename__ = "bookmarks"

    id = Column(String, primary_key=True, default=generate_uuid)
    book_id = Column(String, ForeignKey("books.id", ondelete="CASCADE"), nullable=False)
    chapter_index = Column(Integer, default=0)
    chapter_title = Column(String, default="")
    location = Column(String, nullable=False)
    text = Column(Text, default="")
    note = Column(Text, nullable=True)
    color = Column(String, default="#ffd666")
    created_at = Column(String, nullable=False, default=now_iso)


class Annotation(Base):
    __tablename__ = "annotations"

    id = Column(String, primary_key=True, default=generate_uuid)
    book_id = Column(String, ForeignKey("books.id", ondelete="CASCADE"), nullable=False)
    type = Column(String, nullable=False)
    chapter_index = Column(Integer, default=0)
    chapter_title = Column(String, default="")
    selected_text = Column(Text, default="")
    location = Column(String, nullable=False)
    content = Column(Text, default="")
    color = Column(String, default="#ffd666")
    created_at = Column(String, nullable=False, default=now_iso)
    updated_at = Column(String, nullable=False, default=now_iso)

    __table_args__ = (
        CheckConstraint("type IN ('highlight','note','underline')", name="ck_annotation_type"),
    )


class ReadingProgress(Base):
    __tablename__ = "reading_progress"

    id = Column(String, primary_key=True, default=generate_uuid)
    book_id = Column(String, ForeignKey("books.id", ondelete="CASCADE"), nullable=False, unique=True)
    chapter_index = Column(Integer, default=0)
    chapter_title = Column(String, default="")
    offset = Column(String, default="")
    percentage = Column(Float, default=0.0)
    progress = Column(Float, default=0.0)
    reading_time = Column(Integer, default=0)
    updated_at = Column(String, nullable=False, default=now_iso)

    __table_args__ = (
        CheckConstraint("progress >= 0 AND progress <= 100", name="ck_progress"),
    )


class Setting(Base):
    __tablename__ = "settings"

    key = Column(String, primary_key=True)
    value = Column(Text, nullable=False)
