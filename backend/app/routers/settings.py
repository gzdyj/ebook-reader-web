"""设置路由"""
import json
from typing import Any
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.dialects.sqlite import insert as sqlite_upsert
from app.database import get_db
from app.models import Setting
from app.schemas import SettingSave, StandardResponse

router = APIRouter(prefix="/api/settings", tags=["settings"])


@router.get("", response_model=StandardResponse[dict])
async def get_settings(db: AsyncSession = Depends(get_db)):
    """获取所有设置（key-value 对象）"""
    try:
        result = await db.execute(select(Setting))
        rows = result.scalars().all()

        settings = {}
        for row in rows:
            try:
                settings[row.key] = json.loads(row.value)
            except (json.JSONDecodeError, TypeError):
                settings[row.key] = row.value

        return StandardResponse(success=True, data=settings)
    except Exception as e:
        return StandardResponse(success=False, error=str(e))


@router.put("/{key}", response_model=StandardResponse)
async def save_setting(key: str, data: SettingSave, db: AsyncSession = Depends(get_db)):
    """保存一项设置"""
    try:
        # 将 value 序列化为 JSON 字符串
        if isinstance(data.value, str):
            str_value = data.value
        else:
            str_value = json.dumps(data.value, ensure_ascii=False)

        # Upsert
        stmt = sqlite_upsert(Setting).values(key=key, value=str_value)
        stmt = stmt.on_conflict_do_update(
            index_elements=[Setting.key],
            set_={"value": str_value},
        )
        await db.execute(stmt)
        await db.commit()

        return StandardResponse(success=True, data=None)
    except Exception as e:
        await db.rollback()
        return StandardResponse(success=False, error=str(e))
