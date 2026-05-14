"""分类路由"""
import uuid
from datetime import datetime
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, func
from app.database import get_db
from app.models import Category
from app.schemas import CategoryCreate, CategoryResponse, StandardResponse

router = APIRouter(prefix="/api/categories", tags=["categories"])


def now_iso() -> str:
    return datetime.now().isoformat()


@router.get("", response_model=StandardResponse[list[CategoryResponse]])
async def list_categories(db: AsyncSession = Depends(get_db)):
    """获取所有分类"""
    try:
        result = await db.execute(
            select(Category).order_by(Category.sort_order.asc())
        )
        categories = result.scalars().all()

        data = [
            CategoryResponse(
                id=c.id,
                name=c.name,
                description=c.description,
                color=c.color,
                sort_order=c.sort_order,
                created_at=c.created_at,
            )
            for c in categories
        ]
        return StandardResponse(success=True, data=data)
    except Exception as e:
        return StandardResponse(success=False, error=str(e))


@router.post("", response_model=StandardResponse[CategoryResponse])
async def add_category(data: CategoryCreate, db: AsyncSession = Depends(get_db)):
    """添加分类"""
    try:
        # 获取最大 sort_order
        max_result = await db.execute(select(func.max(Category.sort_order)))
        max_order = max_result.scalar() or 0

        category = Category(
            id=str(uuid.uuid4()),
            name=data.name,
            description=data.description,
            color=data.color,
            sort_order=max_order + 1,
            created_at=now_iso(),
        )
        db.add(category)
        await db.commit()
        await db.refresh(category)

        return StandardResponse(
            success=True,
            data=CategoryResponse(
                id=category.id,
                name=category.name,
                description=category.description,
                color=category.color,
                sort_order=category.sort_order,
                created_at=category.created_at,
            ),
        )
    except Exception as e:
        await db.rollback()
        return StandardResponse(success=False, error=str(e))


@router.delete("/{category_id}", response_model=StandardResponse)
async def delete_category(category_id: str, db: AsyncSession = Depends(get_db)):
    """删除分类"""
    try:
        result = await db.execute(select(Category).where(Category.id == category_id))
        category = result.scalar_one_or_none()
        if not category:
            return StandardResponse(success=False, error="分类不存在")

        await db.delete(category)
        await db.commit()
        return StandardResponse(success=True, data=None)
    except Exception as e:
        await db.rollback()
        return StandardResponse(success=False, error=str(e))
