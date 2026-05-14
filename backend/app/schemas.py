"""Pydantic 请求/响应模型"""
from typing import Optional, Any, TypeVar, Generic
from pydantic import BaseModel, Field


T = TypeVar("T")


class StandardResponse(BaseModel, Generic[T]):
    success: bool = True
    data: Optional[T] = None
    error: Optional[str] = None


# ============ 图书 ============

class BookBase(BaseModel):
    title: str
    author: str = "未知作者"
    format: str
    file_size: int = 0


class BookCreate(BookBase):
    file_path: str


class BookUpdate(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    cover: Optional[str] = None
    category_id: Optional[str] = Field(None, alias="categoryId")
    description: Optional[str] = None

    model_config = {"populate_by_name": True}


class BookPosition(BaseModel):
    chapter_index: int = 0
    chapter_title: str = ""
    offset: str = ""
    percentage: float = 0.0


class BookResponse(BaseModel):
    id: str
    title: str
    author: str
    cover: Optional[str] = None
    format: str
    file_path: str
    file_size: int
    category_id: Optional[str] = None
    description: Optional[str] = None
    created_at: str
    updated_at: str
    last_read_at: Optional[str] = None
    current_position: Optional[BookPosition] = None
    progress: float = 0.0

    class Config:
        from_attributes = True


# ============ 分类 ============

class CategoryCreate(BaseModel):
    name: str
    color: str = "#1890ff"
    description: Optional[str] = None


class CategoryResponse(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    color: str = "#1890ff"
    sort_order: int = 0
    created_at: str

    class Config:
        from_attributes = True


# ============ 书签 ============

class BookmarkCreate(BaseModel):
    book_id: str
    chapter_index: int = 0
    chapter_title: str = ""
    location: str
    text: str = ""
    note: Optional[str] = None
    color: str = "#ffd666"


class BookmarkResponse(BaseModel):
    id: str
    book_id: str
    chapter_index: int
    chapter_title: str
    location: str
    text: str
    note: Optional[str] = None
    color: str
    created_at: str

    class Config:
        from_attributes = True


# ============ 批注 ============

class AnnotationCreate(BaseModel):
    book_id: str
    type: str = "highlight"  # highlight, note, underline
    chapter_index: int = 0
    chapter_title: str = ""
    selected_text: str = ""
    location: str
    content: str = ""
    color: str = "#ffd666"


class AnnotationResponse(BaseModel):
    id: str
    book_id: str
    type: str
    chapter_index: int
    chapter_title: str
    selected_text: str
    location: str
    content: str
    color: str
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


# ============ 阅读进度 ============

class ProgressSave(BaseModel):
    book_id: str
    chapter_index: int = 0
    chapter_title: str = ""
    offset: str = ""
    percentage: float = 0.0
    progress: float = 0.0
    reading_time: int = 0


class ProgressResponse(BaseModel):
    id: str
    book_id: str
    chapter_index: int
    chapter_title: str
    offset: str
    percentage: float
    progress: float
    reading_time: int
    updated_at: str

    class Config:
        from_attributes = True


# ============ 设置 ============

class SettingSave(BaseModel):
    value: Any


class SettingResponse(BaseModel):
    key: str
    value: str

    class Config:
        from_attributes = True


# ============ 目录 ============

class TocEntry(BaseModel):
    id: str
    label: str
    href: str
    subitems: Optional[list["TocEntry"]] = None


# ============ 统计 ============

class StatsResponse(BaseModel):
    books: int
    bookmarks: int
    annotations: int
    categories: int
    total_reading_time: int


# ============ 导出数据 ============

class ExportData(BaseModel):
    version: str = "1.0"
    exported_at: str
    books: list[dict] = []
    bookmarks: list[dict] = []
    annotations: list[dict] = []
    progress: list[dict] = []
    categories: list[dict] = []
    settings: list[dict] = []
