"""书签路由"""
import uuid
from datetime import datetime
from fastapi import APIRouter, Depends
from fastapi.responses import PlainTextResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from app.database import get_db
from app.models import Bookmark
from app.schemas import BookmarkCreate, BookmarkResponse, StandardResponse

router = APIRouter(prefix="/api/bookmarks", tags=["bookmarks"])


def now_iso() -> str:
    return datetime.now().isoformat()


@router.post("", response_model=StandardResponse[BookmarkResponse])
async def add_bookmark(data: BookmarkCreate, db: AsyncSession = Depends(get_db)):
    """添加书签"""
    try:
        bookmark = Bookmark(
            id=str(uuid.uuid4()),
            book_id=data.book_id,
            chapter_index=data.chapter_index,
            chapter_title=data.chapter_title,
            location=data.location,
            text=data.text,
            note=data.note,
            color=data.color,
            created_at=now_iso(),
        )
        db.add(bookmark)
        await db.commit()
        await db.refresh(bookmark)

        return StandardResponse(
            success=True,
            data=BookmarkResponse(
                id=bookmark.id,
                book_id=bookmark.book_id,
                chapter_index=bookmark.chapter_index,
                chapter_title=bookmark.chapter_title,
                location=bookmark.location,
                text=bookmark.text,
                note=bookmark.note,
                color=bookmark.color,
                created_at=bookmark.created_at,
            ),
        )
    except Exception as e:
        await db.rollback()
        return StandardResponse(success=False, error=str(e))


@router.get("/{book_id}", response_model=StandardResponse[list[BookmarkResponse]])
async def list_bookmarks(book_id: str, db: AsyncSession = Depends(get_db)):
    """获取某本书的所有书签"""
    try:
        result = await db.execute(
            select(Bookmark)
            .where(Bookmark.book_id == book_id)
            .order_by(Bookmark.created_at.desc())
        )
        bookmarks = result.scalars().all()

        data = [
            BookmarkResponse(
                id=b.id,
                book_id=b.book_id,
                chapter_index=b.chapter_index,
                chapter_title=b.chapter_title,
                location=b.location,
                text=b.text,
                note=b.note,
                color=b.color,
                created_at=b.created_at,
            )
            for b in bookmarks
        ]
        return StandardResponse(success=True, data=data)
    except Exception as e:
        return StandardResponse(success=False, error=str(e))


@router.delete("/{bookmark_id}", response_model=StandardResponse)
async def delete_bookmark(bookmark_id: str, db: AsyncSession = Depends(get_db)):
    """删除书签"""
    try:
        result = await db.execute(select(Bookmark).where(Bookmark.id == bookmark_id))
        bookmark = result.scalar_one_or_none()
        if not bookmark:
            return StandardResponse(success=False, error="书签不存在")

        await db.delete(bookmark)
        await db.commit()
        return StandardResponse(success=True, data=None)
    except Exception as e:
        await db.rollback()
        return StandardResponse(success=False, error=str(e))


@router.get("/{book_id}/export/markdown")
async def export_bookmarks_markdown(book_id: str, db: AsyncSession = Depends(get_db)):
    """导出书签为 Markdown"""
    try:
        result = await db.execute(
            select(Bookmark)
            .where(Bookmark.book_id == book_id)
            .order_by(Bookmark.created_at.asc())
        )
        bookmarks = result.scalars().all()

        if not bookmarks:
            return PlainTextResponse(content="# 书签导出\n\n暂无书签", media_type="text/markdown")

        md = f"# 书签导出\n\n导出时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        md += "| # | 摘录 | 备注 | 位置 | 创建时间 |\n"
        md += "|---|---|---|---|---|\n"

        for idx, b in enumerate(bookmarks, 1):
            text = (b.text or "").replace("|", "\\|")[:60]
            note = (b.note or "").replace("|", "\\|")[:40]
            md += f"| {idx} | {text} | {note or '-'} | {b.location or '-'} | {b.created_at} |\n"

        return PlainTextResponse(content=md, media_type="text/markdown")
    except Exception as e:
        return StandardResponse(success=False, error=str(e))
