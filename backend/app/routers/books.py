"""图书路由 — 上传、列表、获取、删除、更新、文件流、内容、EPUB TOC/文本、搜索"""
import os
import uuid
import asyncio
import chardet
from datetime import datetime
from typing import List
from fastapi import APIRouter, UploadFile, File, HTTPException, Query, Depends, Form
from fastapi.responses import FileResponse, StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, update
from app.database import get_db
from app.models import Book, ReadingProgress
from app.schemas import BookResponse, BookUpdate, StandardResponse

router = APIRouter(prefix="/api/books", tags=["books"])

UPLOADS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "uploads")
os.makedirs(UPLOADS_DIR, exist_ok=True)

ALLOWED_EXTENSIONS = {"pdf", "epub", "txt"}


def now_iso() -> str:
    return datetime.now().isoformat()


def book_row_to_response(r: Book) -> BookResponse:
    return BookResponse(
        id=r.id,
        title=r.title,
        author=r.author,
        cover=r.cover,
        format=r.format,
        file_path=r.file_path,
        file_size=r.file_size,
        category_id=r.category_id,
        description=r.description,
        created_at=r.created_at,
        updated_at=r.updated_at,
        last_read_at=r.last_read_at,
        current_position={
            "chapter_index": r.current_chapter_index or 0,
            "chapter_title": r.current_chapter_title or "",
            "offset": r.current_offset or "",
            "percentage": r.current_percentage or 0.0,
        } if r.current_chapter_index is not None else None,
        progress=r.progress or 0.0,
    )


@router.post("/upload", response_model=StandardResponse[List[BookResponse]])
async def upload_books(
    files: List[UploadFile] = File(...),
    db: AsyncSession = Depends(get_db),
):
    """上传一本或多本电子书"""
    imported = []
    try:
        for file in files:
            # 检测格式
            filename = file.filename or ""
            ext = os.path.splitext(filename)[1].lower().lstrip(".")
            if ext not in ALLOWED_EXTENSIONS:
                continue

            # 读取文件内容
            content = await file.read()
            file_size = len(content)

            # 使用 UUID 文件名保存
            save_name = f"{uuid.uuid4()}.{ext}"
            save_path = os.path.join(UPLOADS_DIR, save_name)
            with open(save_path, "wb") as f:
                f.write(content)

            # 创建 Book 记录
            book_id = str(uuid.uuid4())
            title = os.path.splitext(filename)[0]
            book = Book(
                id=book_id,
                title=title,
                author="未知作者",
                format=ext,
                file_path=save_path,
                file_size=file_size,
                created_at=now_iso(),
                updated_at=now_iso(),
            )
            db.add(book)

            # 创建对应的阅读进度记录
            progress_id = str(uuid.uuid4())
            progress = ReadingProgress(
                id=progress_id,
                book_id=book_id,
                updated_at=now_iso(),
            )
            db.add(progress)

            imported.append(book)

        await db.commit()

        # 重新查询以获取完整数据
        result = []
        for b in imported:
            await db.refresh(b)
            result.append(book_row_to_response(b))

        return StandardResponse(success=True, data=result)
    except Exception as e:
        await db.rollback()
        return StandardResponse(success=False, error=str(e))


@router.get("", response_model=StandardResponse[List[BookResponse]])
async def list_books(
    category_id: str = Query(None, description="分类 ID 筛选"),
    db: AsyncSession = Depends(get_db),
):
    """获取图书列表，可选分类筛选"""
    try:
        stmt = select(Book).order_by(Book.updated_at.desc())
        if category_id and category_id != "cat-all":
            stmt = stmt.where(Book.category_id == category_id)
        result = await db.execute(stmt)
        books = result.scalars().all()
        return StandardResponse(success=True, data=[book_row_to_response(b) for b in books])
    except Exception as e:
        return StandardResponse(success=False, error=str(e))


@router.get("/{book_id}", response_model=StandardResponse[BookResponse])
async def get_book(book_id: str, db: AsyncSession = Depends(get_db)):
    """获取单本图书"""
    try:
        result = await db.execute(select(Book).where(Book.id == book_id))
        book = result.scalar_one_or_none()
        if not book:
            return StandardResponse(success=False, error="图书不存在")
        return StandardResponse(success=True, data=book_row_to_response(book))
    except Exception as e:
        return StandardResponse(success=False, error=str(e))


@router.delete("/{book_id}", response_model=StandardResponse)
async def delete_book(book_id: str, db: AsyncSession = Depends(get_db)):
    """删除图书及其文件"""
    try:
        result = await db.execute(select(Book).where(Book.id == book_id))
        book = result.scalar_one_or_none()
        if not book:
            return StandardResponse(success=False, error="图书不存在")

        # 删除文件
        if book.file_path and os.path.exists(book.file_path):
            try:
                os.remove(book.file_path)
            except OSError:
                pass

        await db.delete(book)
        await db.commit()
        return StandardResponse(success=True, data=None)
    except Exception as e:
        await db.rollback()
        return StandardResponse(success=False, error=str(e))


@router.patch("/{book_id}", response_model=StandardResponse[BookResponse])
async def update_book(book_id: str, data: BookUpdate, db: AsyncSession = Depends(get_db)):
    """更新图书元数据"""
    try:
        result = await db.execute(select(Book).where(Book.id == book_id))
        book = result.scalar_one_or_none()
        if not book:
            return StandardResponse(success=False, error="图书不存在")

        update_data = data.model_dump(exclude_unset=True)
        if not update_data:
            return StandardResponse(success=False, error="没有要更新的数据")

        update_data["updated_at"] = now_iso()
        stmt = update(Book).where(Book.id == book_id).values(**update_data)
        await db.execute(stmt)
        await db.commit()

        # 刷新
        await db.refresh(book)
        return StandardResponse(success=True, data=book_row_to_response(book))
    except Exception as e:
        await db.rollback()
        return StandardResponse(success=False, error=str(e))


@router.get("/{book_id}/file")
async def serve_book_file(book_id: str, db: AsyncSession = Depends(get_db)):
    """流式返回图书文件"""
    try:
        result = await db.execute(select(Book).where(Book.id == book_id))
        book = result.scalar_one_or_none()
        if not book:
            raise HTTPException(status_code=404, detail="图书不存在")

        if not book.file_path or not os.path.exists(book.file_path):
            raise HTTPException(status_code=404, detail="文件不存在")

        return FileResponse(
            book.file_path,
            media_type="application/octet-stream",
            filename=f"{book.title}.{book.format}",
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{book_id}/content", response_model=StandardResponse[str])
async def get_book_content(book_id: str, db: AsyncSession = Depends(get_db)):
    """获取 TXT 图书文本内容（自动检测编码）"""
    try:
        result = await db.execute(select(Book).where(Book.id == book_id))
        book = result.scalar_one_or_none()
        if not book:
            return StandardResponse(success=False, error="图书不存在")

        if book.format != "txt":
            return StandardResponse(success=False, error="该接口仅支持 TXT 格式")

        if not book.file_path or not os.path.exists(book.file_path):
            return StandardResponse(success=False, error="文件不存在")

        # 读取文件，使用 chardet 检测编码
        loop = asyncio.get_event_loop()
        with open(book.file_path, "rb") as f:
            raw = f.read()

        detected = await loop.run_in_executor(None, chardet.detect, raw)
        encoding = detected.get("encoding", "utf-8") if detected else "utf-8"

        try:
            text = raw.decode(encoding)
        except (UnicodeDecodeError, LookupError):
            # 回退编码
            for fallback in ["utf-8", "gbk", "gb2312", "latin-1"]:
                try:
                    text = raw.decode(fallback)
                    break
                except UnicodeDecodeError:
                    continue
            else:
                return StandardResponse(success=False, error="无法识别文件编码")

        return StandardResponse(success=True, data=text)
    except Exception as e:
        return StandardResponse(success=False, error=str(e))


@router.get("/{book_id}/epub/toc", response_model=StandardResponse)
async def get_epub_toc(book_id: str, db: AsyncSession = Depends(get_db)):
    """解析 EPUB 目录 (使用 ebooklib)"""
    try:
        from ebooklib import epub

        result = await db.execute(select(Book).where(Book.id == book_id))
        book = result.scalar_one_or_none()
        if not book:
            return StandardResponse(success=False, error="图书不存在")

        if book.format != "epub":
            return StandardResponse(success=False, error="该接口仅支持 EPUB 格式")

        if not book.file_path or not os.path.exists(book.file_path):
            return StandardResponse(success=False, error="文件不存在")

        loop = asyncio.get_event_loop()

        def parse_toc():
            ebook = epub.read_epub(book.file_path)
            toc_entries = []
            for item in ebook.toc:
                if isinstance(item, epub.Link):
                    toc_entries.append({
                        "id": item.uid or f"toc-{len(toc_entries)}",
                        "label": item.title or "",
                        "href": item.href or "",
                    })
                elif isinstance(item, tuple) and len(item) >= 1:
                    section = item[0]
                    if isinstance(section, epub.Link):
                        toc_entries.append({
                            "id": section.uid or f"toc-{len(toc_entries)}",
                            "label": section.title or "",
                            "href": section.href or "",
                        })
            return toc_entries

        toc = await loop.run_in_executor(None, parse_toc)
        return StandardResponse(success=True, data=toc)
    except Exception as e:
        return StandardResponse(success=False, error=str(e))


@router.get("/{book_id}/epub/text", response_model=StandardResponse[str])
async def get_epub_text(book_id: str, db: AsyncSession = Depends(get_db)):
    """提取 EPUB 全文文本 (使用 ebooklib + beautifulsoup4)"""
    try:
        from ebooklib import epub
        from bs4 import BeautifulSoup

        result = await db.execute(select(Book).where(Book.id == book_id))
        book = result.scalar_one_or_none()
        if not book:
            return StandardResponse(success=False, error="图书不存在")

        if book.format != "epub":
            return StandardResponse(success=False, error="该接口仅支持 EPUB 格式")

        if not book.file_path or not os.path.exists(book.file_path):
            return StandardResponse(success=False, error="文件不存在")

        loop = asyncio.get_event_loop()

        def extract_text():
            ebook = epub.read_epub(book.file_path)
            full_text_parts = []
            for item in ebook.get_items_of_type(ebooklib.ITEM_DOCUMENT):
                soup = BeautifulSoup(item.get_body_content(), "html.parser")
                text = soup.get_text(separator="\n", strip=True)
                if text:
                    full_text_parts.append(text)
            return "\n\n".join(full_text_parts)

        text = await loop.run_in_executor(None, extract_text)
        return StandardResponse(success=True, data=text)
    except Exception as e:
        return StandardResponse(success=False, error=str(e))


@router.get("/{book_id}/search", response_model=StandardResponse)
async def search_book(
    book_id: str,
    keyword: str = Query(..., description="搜索关键词"),
    db: AsyncSession = Depends(get_db),
):
    """在 TXT 或 EPUB 内容中搜索关键词"""
    try:
        result = await db.execute(select(Book).where(Book.id == book_id))
        book = result.scalar_one_or_none()
        if not book:
            return StandardResponse(success=False, error="图书不存在")

        if not keyword:
            return StandardResponse(success=False, error="请提供搜索关键词")

        if not book.file_path or not os.path.exists(book.file_path):
            return StandardResponse(success=False, error="文件不存在")

        loop = asyncio.get_event_loop()
        lower_keyword = keyword.lower()
        search_results = []

        if book.format == "txt":
            with open(book.file_path, "rb") as f:
                raw = f.read()
            detected = await loop.run_in_executor(None, chardet.detect, raw)
            encoding = detected.get("encoding", "utf-8") if detected else "utf-8"
            try:
                text = raw.decode(encoding)
            except (UnicodeDecodeError, LookupError):
                for fallback in ["utf-8", "gbk", "gb2312", "latin-1"]:
                    try:
                        text = raw.decode(fallback)
                        break
                    except UnicodeDecodeError:
                        continue
                else:
                    return StandardResponse(success=False, error="无法识别文件编码")

            lines = text.split("\n")
            for idx, line in enumerate(lines):
                if lower_keyword in line.lower():
                    search_results.append({
                        "context": line[:300],
                        "offset": idx,
                        "match_text": line[:100],
                        "book_id": book_id,
                        "book_title": book.title,
                    })

        elif book.format == "epub":
            from ebooklib import epub
            from bs4 import BeautifulSoup

            def extract_and_search():
                ebook = epub.read_epub(book.file_path)
                results = []
                para_idx = 0
                for item in ebook.get_items_of_type(ebooklib.ITEM_DOCUMENT):
                    soup = BeautifulSoup(item.get_body_content(), "html.parser")
                    text = soup.get_text(separator="\n", strip=True)
                    paragraphs = [p.strip() for p in text.split("\n") if p.strip()]
                    for para in paragraphs:
                        if lower_keyword in para.lower():
                            results.append({
                                "context": para[:300],
                                "offset": para_idx,
                                "chapter_index": para_idx,
                                "match_text": para[:100],
                                "book_id": book_id,
                                "book_title": book.title,
                            })
                        para_idx += 1
                return results

            search_results = await loop.run_in_executor(None, extract_and_search)

        # 最多返回 100 条
        return StandardResponse(success=True, data=search_results[:100])
    except Exception as e:
        return StandardResponse(success=False, error=str(e))
