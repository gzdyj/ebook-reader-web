"""FastAPI 主应用 — 图书阅读器 Web 后端"""
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from app.database import create_tables, engine
from app.routers import books, progress, bookmarks, annotations, categories, settings, data

# 确保 uploads 目录存在
UPLOADS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "uploads")
os.makedirs(UPLOADS_DIR, exist_ok=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时：创建所有表
    await create_tables()
    yield
    # 关闭时：释放引擎
    await engine.dispose()


app = FastAPI(
    title="图书阅读器 API",
    description="Web 版电子书阅读器后端服务",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — 开发环境允许所有来源
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 静态文件服务 — 上传的图书文件
app.mount("/uploads", StaticFiles(directory=UPLOADS_DIR), name="uploads")

# 注册所有路由
app.include_router(books.router)
app.include_router(progress.router)
app.include_router(bookmarks.router)
app.include_router(annotations.router)
app.include_router(categories.router)
app.include_router(settings.router)
app.include_router(data.router)


@app.get("/")
async def root():
    return {"success": True, "data": {"service": "图书阅读器 API", "version": "1.0.0", "status": "running"}}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
