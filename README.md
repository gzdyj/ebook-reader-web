# 📚 图书阅读器 Web 版 (E-Book Reader Web)

> 多功能 Web 电子书阅读器，支持 PDF / EPUB / TXT 三大格式，Docker 一键部署。

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![React](https://img.shields.io/badge/React-18.x-61DAFB?logo=react)](https://react.dev/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi)](https://fastapi.tiangolo.com/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.x-3178C6?logo=typescript)](https://www.typescriptlang.org/)
[![Ant Design](https://img.shields.io/badge/Ant%20Design-5.x-0170FE?logo=antdesign)](https://ant.design/)

---

## ✨ 核心功能

### 📖 多格式阅读引擎
| 格式 | 引擎 | 特性 |
|------|------|------|
| **PDF** | pdfjs-dist 4.x | 缩放、页码跳转、Canvas 渲染 |
| **EPUB** | epubjs 0.3.x | 流式排版、目录导航、字号/主题同步 |
| **TXT** | 服务端 + 编码检测 | UTF-8/GBK 自动识别、分页/滚动双模式 |

### 📚 图书管理
- 📤 **文件上传**：支持 PDF / EPUB / TXT 上传
- 🗂️ **分类管理**：自定义分类标签，支持增删改
- 🔄 **网格/列表视图**：一键切换图书展示方式
- ✏️ **元数据编辑**：封面、书名、作者、分类自由编辑

### 🎨 阅读体验
- 🌗 **三主题切换**：浅色 / 深色 / 护眼模式
- 🔤 **字体自定义**：字体族、字号、行高自由调节
- 📜 **自动滚动**：可调速度自动滚动

### 🔖 书签与笔记
- 📌 **书签管理**：添加/删除/列表 + 位置跳转
- ✍️ **批注系统**：高亮、下划线、笔记三种类型
- 🎨 **颜色标记**：五色标记选择
- 📤 **多格式导出**：JSON 和 Markdown

### 🔍 全文搜索
- 实时搜索 + 关键词高亮
- 结果点击跳转到原文位置
- 支持 EPUB 和 TXT 格式

---

## 🏗️ 技术架构

```
┌──────────────────────────────────────────────────┐
│                    Nginx (Frontend)               │
│  ┌────────────────────────────────────────────┐  │
│  │     React 18 + TypeScript + Ant Design      │  │
│  │   pdfjs-dist / epubjs / TXT renderer        │  │
│  └──────────────────┬─────────────────────────┘  │
│                     │ HTTP REST API               │
├─────────────────────┼────────────────────────────┤
│               FastAPI (Backend)                   │
│  ┌──────────────────┼──────────────────────────┐ │
│  │   /api/books  /api/bookmarks  /api/settings │ │
│  │   /api/progress  /api/annotations  /api/data│ │
│  └──────────────────┬──────────────────────────┘ │
│                     │                             │
│  ┌──────────────────┴──────────────────────────┐ │
│  │     SQLite (aiosqlite) + 文件存储            │ │
│  └─────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────┘
```

---

## 🚀 快速开始

### 环境要求

- **Docker** 和 **Docker Compose** 已安装

### Docker 一键部署

```bash
git clone https://github.com/gzdyj/ebook-reader-web.git
cd ebook-reader-web
docker-compose up -d
```

部署完成后访问 **http://localhost:8081** 即可使用。

### 手动开发运行

**后端：**
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**前端：**
```bash
cd frontend
npm install
npm run dev
```

前端运行在 http://localhost:3000，通过 Vite 代理转发 API 请求到后端。

---

## 📁 项目结构

```
ebook-reader-web/
├── backend/                     # FastAPI 后端
│   ├── app/
│   │   ├── main.py              # 应用入口 + CORS + 路由注册
│   │   ├── database.py          # SQLAlchemy + aiosqlite
│   │   ├── models.py            # ORM 模型定义
│   │   ├── schemas.py           # Pydantic 请求/响应模型
│   │   └── routers/
│   │       ├── books.py         # 图书上传/管理/搜索 API
│   │       ├── progress.py      # 阅读进度 API
│   │       ├── bookmarks.py     # 书签 API
│   │       ├── annotations.py   # 批注笔记 API
│   │       ├── categories.py    # 分类管理 API
│   │       ├── settings.py      # 设置 API
│   │       └── data.py          # 数据导入导出 API
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                    # React 前端
│   ├── src/
│   │   ├── main.tsx             # React 入口
│   │   ├── App.tsx              # 根组件 + 路由 + 布局
│   │   ├── types.ts             # TypeScript 类型定义
│   │   ├── api/
│   │   │   └── index.ts         # REST API 客户端（axios）
│   │   ├── store/
│   │   │   ├── bookshelfStore.ts
│   │   │   ├── readerStore.ts
│   │   │   └── settingsStore.ts
│   │   ├── pages/
│   │   │   ├── BookshelfPage.tsx
│   │   │   ├── ReaderPage.tsx
│   │   │   └── SettingsPage.tsx
│   │   ├── components/
│   │   │   ├── Bookshelf/       # BookCard / BookGrid / BookList / ImportDialog
│   │   │   └── Reader/          # SearchPanel / TOCPanel
│   │   └── styles/
│   │       └── global.css
│   ├── index.html
│   ├── package.json
│   ├── vite.config.ts
│   ├── nginx.conf
│   └── Dockerfile
├── docker-compose.yml            # Docker 编排
└── README.md
```

---

## 🎮 使用说明

### 上传图书
1. 点击「📥 导入图书」
2. 选择本地 PDF / EPUB / TXT 文件上传
3. 支持批量上传

### 阅读图书
1. 点击图书卡片「打开」按钮进入阅读器
2. 工具栏：返回书架 / 缩放 / 主题切换 / 字号 / 搜索
3. 阅读进度自动保存，下次打开自动恢复

### 书签与笔记
- 阅读页可添加书签和文本批注
- 支持导出为 Markdown 文件

---

## 📄 License

MIT © 2026
