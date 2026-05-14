"""阅读进度路由"""
from datetime import datetime
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from app.database import get_db
from app.models import ReadingProgress, Book
from app.schemas import ProgressSave, ProgressResponse, StandardResponse

router = APIRouter(prefix="/api/progress", tags=["progress"])


def now_iso() -> str:
    return datetime.now().isoformat()


@router.post("", response_model=StandardResponse)
async def save_progress(data: ProgressSave, db: AsyncSession = Depends(get_db)):
    """保存阅读进度"""
    try:
        # 更新阅读进度表
        stmt = (
            update(ReadingProgress)
            .where(ReadingProgress.book_id == data.book_id)
            .values(
                chapter_index=data.chapter_index,
                chapter_title=data.chapter_title,
                offset=data.offset,
                percentage=data.percentage,
                progress=data.progress,
                reading_time=ReadingProgress.reading_time + data.reading_time,
                updated_at=now_iso(),
            )
        )
        await db.execute(stmt)

        # 同步更新图书表
        stmt_book = (
            update(Book)
            .where(Book.id == data.book_id)
            .values(
                current_chapter_index=data.chapter_index,
                current_chapter_title=data.chapter_title,
                current_offset=data.offset,
                current_percentage=data.percentage,
                progress=data.progress,
                last_read_at=now_iso(),
                updated_at=now_iso(),
            )
        )
        await db.execute(stmt_book)
        await db.commit()

        return StandardResponse(success=True, data=None)
    except Exception as e:
        await db.rollback()
        return StandardResponse(success=False, error=str(e))


@router.get("/{book_id}", response_model=StandardResponse[ProgressResponse])
async def get_progress(book_id: str, db: AsyncSession = Depends(get_db)):
    """获取阅读进度"""
    try:
        result = await db.execute(
            select(ReadingProgress).where(ReadingProgress.book_id == book_id)
        )
        progress = result.scalar_one_or_none()

        if not progress:
            return StandardResponse(success=True, data=None)

        return StandardResponse(
            success=True,
            data=ProgressResponse(
                id=progress.id,
                book_id=progress.book_id,
                chapter_index=progress.chapter_index,
                chapter_title=progress.chapter_title,
                offset=progress.offset,
                percentage=progress.percentage,
                progress=progress.progress,
                reading_time=progress.reading_time,
                updated_at=progress.updated_at,
            ),
        )
    except Exception as e:
        return StandardResponse(success=False, error=str(e))
