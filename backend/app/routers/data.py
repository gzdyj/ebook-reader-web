"""数据管理路由 — 统计、导出、导入、清除缓存"""
import json
import asyncio
from datetime import datetime
from fastapi import APIRouter, Depends, UploadFile, File
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text, delete
from app.database import get_db
from app.models import Book, Bookmark, Annotation, ReadingProgress, Category, Setting
from app.schemas import StandardResponse, StatsResponse

router = APIRouter(prefix="/api/data", tags=["data"])


def now_iso() -> str:
    return datetime.now().isoformat()


@router.get("/stats", response_model=StandardResponse[StatsResponse])
async def get_stats(db: AsyncSession = Depends(get_db)):
    """获取统计数据"""
    try:
        book_count = (await db.execute(select(text("1")).select_from(Book))).scalars().all()
        book_count = len(book_count) if book_count else 0
        # 更可靠的方式
        from sqlalchemy import func
        result = await db.execute(select(func.count(Book.id)))
        book_count = result.scalar() or 0
        result = await db.execute(select(func.count(Bookmark.id)))
        bookmark_count = result.scalar() or 0
        result = await db.execute(select(func.count(Annotation.id)))
        annotation_count = result.scalar() or 0
        result = await db.execute(select(func.count(Category.id)))
        category_count = result.scalar() or 0
        result = await db.execute(select(func.coalesce(func.sum(ReadingProgress.reading_time), 0)))
        total_reading_time = result.scalar() or 0

        return StandardResponse(
            success=True,
            data=StatsResponse(
                books=book_count,
                bookmarks=bookmark_count,
                annotations=annotation_count,
                categories=category_count,
                total_reading_time=int(total_reading_time),
            ),
        )
    except Exception as e:
        return StandardResponse(success=False, error=str(e))


async def _rows_to_dicts(result):
    """将 SQLAlchemy 结果转为 dict 列表"""
    rows = []
    for obj in result.scalars().all():
        d = {}
        for col in obj.__table__.columns:
            d[col.name] = getattr(obj, col.name)
        rows.append(d)
    return rows


@router.get("/export")
async def export_data(db: AsyncSession = Depends(get_db)):
    """导出所有数据为 JSON 文件"""
    try:
        # 查询所有数据
        books_result = await db.execute(select(Book))
        books = await _rows_to_dicts(books_result)

        bookmarks_result = await db.execute(select(Bookmark))
        bookmarks = await _rows_to_dicts(bookmarks_result)

        annotations_result = await db.execute(select(Annotation))
        annotations = await _rows_to_dicts(annotations_result)

        progress_result = await db.execute(select(ReadingProgress))
        progress = await _rows_to_dicts(progress_result)

        categories_result = await db.execute(select(Category))
        categories = await _rows_to_dicts(categories_result)

        settings_result = await db.execute(select(Setting))
        settings = [{"key": s.key, "value": s.value} for s in settings_result.scalars().all()]

        export_data = {
            "version": "1.0",
            "exported_at": now_iso(),
            "books": books,
            "bookmarks": bookmarks,
            "annotations": annotations,
            "progress": progress,
            "categories": categories,
            "settings": settings,
        }

        json_str = json.dumps(export_data, ensure_ascii=False, indent=2)
        return Response(
            content=json_str,
            media_type="application/json",
            headers={
                "Content-Disposition": f"attachment; filename=ebook-reader-backup-{datetime.now().strftime('%Y%m%d%H%M%S')}.json"
            },
        )
    except Exception as e:
        return StandardResponse(success=False, error=str(e))


@router.post("/import", response_model=StandardResponse)
async def import_data(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    """从 JSON 文件导入数据"""
    try:
        content = await file.read()
        data = json.loads(content.decode("utf-8"))
        count = 0

        # 导入分类
        if data.get("categories"):
            for c in data["categories"]:
                try:
                    category = Category(
                        id=c.get("id", str(__import__("uuid").uuid4())),
                        name=c.get("name", "未命名"),
                        description=c.get("description"),
                        color=c.get("color", "#1890ff"),
                        sort_order=c.get("sort_order", 0),
                        created_at=c.get("created_at", now_iso()),
                    )
                    db.add(category)
                    count += 1
                except Exception:
                    db.rollback()
                    continue

        await db.commit()

        # 导入图书
        if data.get("books"):
            for b in data["books"]:
                try:
                    book = Book(
                        id=b.get("id", str(__import__("uuid").uuid4())),
                        title=b.get("title", "未命名"),
                        author=b.get("author", "未知作者"),
                        cover=b.get("cover"),
                        format=b.get("format", "txt"),
                        file_path=b.get("file_path", ""),
                        file_size=b.get("file_size", 0),
                        category_id=b.get("category_id"),
                        description=b.get("description"),
                        created_at=b.get("created_at", now_iso()),
                        updated_at=b.get("updated_at", now_iso()),
                        last_read_at=b.get("last_read_at"),
                        current_chapter_index=b.get("current_chapter_index", 0),
                        current_chapter_title=b.get("current_chapter_title", ""),
                        current_offset=b.get("current_offset", ""),
                        current_percentage=b.get("current_percentage", 0.0),
                        progress=b.get("progress", 0.0),
                    )
                    db.add(book)
                    count += 1
                except Exception:
                    db.rollback()
                    continue

        await db.commit()

        # 导入进度
        if data.get("progress"):
            for p in data["progress"]:
                try:
                    progress = ReadingProgress(
                        id=p.get("id", str(__import__("uuid").uuid4())),
                        book_id=p.get("book_id", ""),
                        chapter_index=p.get("chapter_index", 0),
                        chapter_title=p.get("chapter_title", ""),
                        offset=p.get("offset", ""),
                        percentage=p.get("percentage", 0.0),
                        progress=p.get("progress", 0.0),
                        reading_time=p.get("reading_time", 0),
                        updated_at=p.get("updated_at", now_iso()),
                    )
                    db.add(progress)
                    count += 1
                except Exception:
                    db.rollback()
                    continue

        await db.commit()

        # 导入书签
        if data.get("bookmarks"):
            for bm in data["bookmarks"]:
                try:
                    bookmark = Bookmark(
                        id=bm.get("id", str(__import__("uuid").uuid4())),
                        book_id=bm.get("book_id", ""),
                        chapter_index=bm.get("chapter_index", 0),
                        chapter_title=bm.get("chapter_title", ""),
                        location=bm.get("location", ""),
                        text=bm.get("text", ""),
                        note=bm.get("note"),
                        color=bm.get("color", "#ffd666"),
                        created_at=bm.get("created_at", now_iso()),
                    )
                    db.add(bookmark)
                    count += 1
                except Exception:
                    db.rollback()
                    continue

        await db.commit()

        # 导入批注
        if data.get("annotations"):
            for a in data["annotations"]:
                try:
                    annotation = Annotation(
                        id=a.get("id", str(__import__("uuid").uuid4())),
                        book_id=a.get("book_id", ""),
                        type=a.get("type", "highlight"),
                        chapter_index=a.get("chapter_index", 0),
                        chapter_title=a.get("chapter_title", ""),
                        selected_text=a.get("selected_text", ""),
                        location=a.get("location", ""),
                        content=a.get("content", ""),
                        color=a.get("color", "#ffd666"),
                        created_at=a.get("created_at", now_iso()),
                        updated_at=a.get("updated_at", now_iso()),
                    )
                    db.add(annotation)
                    count += 1
                except Exception:
                    db.rollback()
                    continue

        await db.commit()

        return StandardResponse(success=True, data={"count": count})
    except Exception as e:
        await db.rollback()
        return StandardResponse(success=False, error=str(e))


@router.post("/clear-cache", response_model=StandardResponse)
async def clear_cache(db: AsyncSession = Depends(get_db)):
    """清除所有数据"""
    try:
        await db.execute(delete(Annotation))
        await db.execute(delete(Bookmark))
        await db.execute(delete(ReadingProgress))
        await db.execute(delete(Book))
        await db.execute(delete(Category))
        await db.execute(delete(Setting))
        await db.commit()

        # VACUUM 压缩数据库
        await db.execute(text("VACUUM"))
        await db.commit()

        return StandardResponse(success=True, data={"message": "所有数据已清除，数据库已压缩"})
    except Exception as e:
        await db.rollback()
        return StandardResponse(success=False, error=str(e))
