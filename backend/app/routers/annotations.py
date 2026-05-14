"""批注/笔记路由"""
import uuid
from datetime import datetime
from fastapi import APIRouter, Depends
from fastapi.responses import PlainTextResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from app.database import get_db
from app.models import Annotation
from app.schemas import AnnotationCreate, AnnotationResponse, StandardResponse

router = APIRouter(prefix="/api/annotations", tags=["annotations"])


def now_iso() -> str:
    return datetime.now().isoformat()


@router.post("", response_model=StandardResponse[AnnotationResponse])
async def add_annotation(data: AnnotationCreate, db: AsyncSession = Depends(get_db)):
    """添加批注"""
    try:
        annotation = Annotation(
            id=str(uuid.uuid4()),
            book_id=data.book_id,
            type=data.type,
            chapter_index=data.chapter_index,
            chapter_title=data.chapter_title,
            selected_text=data.selected_text,
            location=data.location,
            content=data.content,
            color=data.color,
            created_at=now_iso(),
            updated_at=now_iso(),
        )
        db.add(annotation)
        await db.commit()
        await db.refresh(annotation)

        return StandardResponse(
            success=True,
            data=AnnotationResponse(
                id=annotation.id,
                book_id=annotation.book_id,
                type=annotation.type,
                chapter_index=annotation.chapter_index,
                chapter_title=annotation.chapter_title,
                selected_text=annotation.selected_text,
                location=annotation.location,
                content=annotation.content,
                color=annotation.color,
                created_at=annotation.created_at,
                updated_at=annotation.updated_at,
            ),
        )
    except Exception as e:
        await db.rollback()
        return StandardResponse(success=False, error=str(e))


@router.get("/{book_id}", response_model=StandardResponse[list[AnnotationResponse]])
async def list_annotations(book_id: str, db: AsyncSession = Depends(get_db)):
    """获取某本书的所有批注"""
    try:
        result = await db.execute(
            select(Annotation)
            .where(Annotation.book_id == book_id)
            .order_by(Annotation.created_at.desc())
        )
        annotations = result.scalars().all()

        data = [
            AnnotationResponse(
                id=a.id,
                book_id=a.book_id,
                type=a.type,
                chapter_index=a.chapter_index,
                chapter_title=a.chapter_title,
                selected_text=a.selected_text,
                location=a.location,
                content=a.content,
                color=a.color,
                created_at=a.created_at,
                updated_at=a.updated_at,
            )
            for a in annotations
        ]
        return StandardResponse(success=True, data=data)
    except Exception as e:
        return StandardResponse(success=False, error=str(e))


@router.delete("/{annotation_id}", response_model=StandardResponse)
async def delete_annotation(annotation_id: str, db: AsyncSession = Depends(get_db)):
    """删除批注"""
    try:
        result = await db.execute(select(Annotation).where(Annotation.id == annotation_id))
        annotation = result.scalar_one_or_none()
        if not annotation:
            return StandardResponse(success=False, error="批注不存在")

        await db.delete(annotation)
        await db.commit()
        return StandardResponse(success=True, data=None)
    except Exception as e:
        await db.rollback()
        return StandardResponse(success=False, error=str(e))


@router.get("/{book_id}/export/json")
async def export_annotations_json(book_id: str, db: AsyncSession = Depends(get_db)):
    """导出批注为 JSON"""
    import json
    from fastapi.responses import Response

    try:
        result = await db.execute(
            select(Annotation)
            .where(Annotation.book_id == book_id)
            .order_by(Annotation.created_at.desc())
        )
        annotations = result.scalars().all()

        data = [
            {
                "selected_text": a.selected_text,
                "content": a.content,
                "type": a.type,
                "color": a.color,
                "chapter_title": a.chapter_title,
                "location": a.location,
                "created_at": a.created_at,
            }
            for a in annotations
        ]

        return Response(
            content=json.dumps(data, ensure_ascii=False, indent=2),
            media_type="application/json",
            headers={"Content-Disposition": f"attachment; filename=annotations-{book_id[:8]}.json"},
        )
    except Exception as e:
        return StandardResponse(success=False, error=str(e))


@router.get("/{book_id}/export/markdown")
async def export_annotations_markdown(book_id: str, db: AsyncSession = Depends(get_db)):
    """导出批注为 Markdown"""
    try:
        result = await db.execute(
            select(Annotation)
            .where(Annotation.book_id == book_id)
            .order_by(Annotation.created_at.asc())
        )
        annotations = result.scalars().all()

        if not annotations:
            return PlainTextResponse(content="# 批注导出\n\n暂无批注", media_type="text/markdown")

        md = f"# 批注导出\n\n导出时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        md += "## 批注列表\n\n"

        for idx, a in enumerate(annotations, 1):
            type_label = {"highlight": "高亮", "note": "笔记", "underline": "下划线"}.get(a.type, a.type)
            md += f"### {idx}. {a.selected_text or '（无摘录）'}\n\n"
            md += f"- **类型**: {type_label}\n"
            md += f"- **颜色**: {a.color or '#ffd666'}\n"
            md += f"- **位置**: {a.location or '-'}\n"
            md += f"- **创建时间**: {a.created_at}\n"
            if a.content:
                md += f"- **备注**: {a.content}\n"
            md += "\n---\n\n"

        return PlainTextResponse(content=md, media_type="text/markdown")
    except Exception as e:
        return StandardResponse(success=False, error=str(e))
