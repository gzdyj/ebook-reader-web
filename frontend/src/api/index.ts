import axios from 'axios'
import type { Book, Bookmark, Annotation, Category, ReadingProgress, AppSettings, TocEntry, SearchResult, ImportResult, ApiResponse } from '../types'

const api = axios.create({ baseURL: '/api' })

// ============ 图书 API ============

export const bookApi = {
  upload: async (files: File[]): Promise<ApiResponse<ImportResult[]>> => {
    const formData = new FormData()
    files.forEach(f => formData.append('files', f))
    const res = await api.post<ApiResponse<ImportResult[]>>('/books/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    return res.data
  },

  list: async (categoryId?: string): Promise<ApiResponse<Book[]>> => {
    const res = await api.get<ApiResponse<Book[]>>('/books', { params: categoryId ? { categoryId } : {} })
    return res.data
  },

  get: async (id: string): Promise<ApiResponse<Book>> => {
    const res = await api.get<ApiResponse<Book>>(`/books/${id}`)
    return res.data
  },

  delete: async (id: string): Promise<ApiResponse<void>> => {
    const res = await api.delete<ApiResponse<void>>(`/books/${id}`)
    return res.data
  },

  update: async (id: string, data: Partial<Book>): Promise<ApiResponse<void>> => {
    const res = await api.patch<ApiResponse<void>>(`/books/${id}`, data)
    return res.data
  },

  getFileUrl: (id: string): string => `/api/books/${id}/file`,

  getFilePath: async (id: string): Promise<ApiResponse<string>> => {
    const res = await api.get<ApiResponse<string>>(`/books/${id}/file-path`)
    return res.data
  },

  getContent: async (id: string): Promise<ApiResponse<string>> => {
    const res = await api.get<ApiResponse<string>>(`/books/${id}/content`)
    return res.data
  },

  getEpubToc: async (id: string): Promise<ApiResponse<TocEntry[]>> => {
    const res = await api.get<ApiResponse<TocEntry[]>>(`/books/${id}/epub/toc`)
    return res.data
  },

  search: async (id: string, keyword: string): Promise<ApiResponse<SearchResult[]>> => {
    const res = await api.get<ApiResponse<SearchResult[]>>(`/books/${id}/search`, { params: { keyword } })
    return res.data
  },
}

// ============ 阅读进度 API ============

export const progressApi = {
  get: async (bookId: string): Promise<ApiResponse<ReadingProgress>> => {
    const res = await api.get<ApiResponse<ReadingProgress>>(`/progress/${bookId}`)
    return res.data
  },

  save: async (bookId: string, data: ReadingProgress): Promise<ApiResponse<void>> => {
    const res = await api.post<ApiResponse<void>>(`/progress/${bookId}`, data)
    return res.data
  },
}

// ============ 书签 API ============

export const bookmarkApi = {
  list: async (bookId: string): Promise<ApiResponse<Bookmark[]>> => {
    const res = await api.get<ApiResponse<Bookmark[]>>(`/bookmarks/${bookId}`)
    return res.data
  },

  add: async (bookmark: Omit<Bookmark, 'id' | 'createdAt'>): Promise<ApiResponse<Bookmark>> => {
    const res = await api.post<ApiResponse<Bookmark>>('/bookmarks', bookmark)
    return res.data
  },

  delete: async (id: string): Promise<ApiResponse<void>> => {
    const res = await api.delete<ApiResponse<void>>(`/bookmarks/${id}`)
    return res.data
  },

  exportMarkdown: async (bookId: string): Promise<ApiResponse<string>> => {
    const res = await api.get<ApiResponse<string>>(`/bookmarks/${bookId}/export/md`)
    return res.data
  },
}

// ============ 笔记/批注 API ============

export const annotationApi = {
  list: async (bookId: string): Promise<ApiResponse<Annotation[]>> => {
    const res = await api.get<ApiResponse<Annotation[]>>(`/annotations/${bookId}`)
    return res.data
  },

  add: async (annotation: Omit<Annotation, 'id' | 'createdAt' | 'updatedAt'>): Promise<ApiResponse<Annotation>> => {
    const res = await api.post<ApiResponse<Annotation>>('/annotations', annotation)
    return res.data
  },

  delete: async (id: string): Promise<ApiResponse<void>> => {
    const res = await api.delete<ApiResponse<void>>(`/annotations/${id}`)
    return res.data
  },

  exportJson: async (bookId: string): Promise<ApiResponse<string>> => {
    const res = await api.get<ApiResponse<string>>(`/annotations/${bookId}/export`)
    return res.data
  },

  exportMarkdown: async (bookId: string): Promise<ApiResponse<string>> => {
    const res = await api.get<ApiResponse<string>>(`/annotations/${bookId}/export/md`)
    return res.data
  },
}

// ============ 分类 API ============

export const categoryApi = {
  list: async (): Promise<ApiResponse<Category[]>> => {
    const res = await api.get<ApiResponse<Category[]>>('/categories')
    return res.data
  },

  add: async (name: string, color?: string): Promise<ApiResponse<Category>> => {
    const res = await api.post<ApiResponse<Category>>('/categories', { name, color })
    return res.data
  },

  delete: async (id: string): Promise<ApiResponse<void>> => {
    const res = await api.delete<ApiResponse<void>>(`/categories/${id}`)
    return res.data
  },
}

// ============ 设置 API ============

export const settingsApi = {
  get: async (): Promise<ApiResponse<AppSettings>> => {
    const res = await api.get<ApiResponse<AppSettings>>('/settings')
    return res.data
  },

  save: async (key: string, value: any): Promise<ApiResponse<void>> => {
    const res = await api.post<ApiResponse<void>>('/settings', { key, value })
    return res.data
  },

  reset: async (): Promise<ApiResponse<void>> => {
    const res = await api.post<ApiResponse<void>>('/settings/reset')
    return res.data
  },
}

// ============ 数据管理 API ============

export const dataApi = {
  export: async (): Promise<ApiResponse<string>> => {
    const res = await api.get<ApiResponse<string>>('/data/export')
    return res.data
  },

  import: async (file: File): Promise<ApiResponse<number>> => {
    const formData = new FormData()
    formData.append('file', file)
    const res = await api.post<ApiResponse<number>>('/data/import', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    return res.data
  },

  stats: async (): Promise<ApiResponse<any>> => {
    const res = await api.get<ApiResponse<any>>('/data/stats')
    return res.data
  },

  clearCache: async (): Promise<ApiResponse<string>> => {
    const res = await api.post<ApiResponse<string>>('/cache/clear')
    return res.data
  },
}

// ============ 调试 API ============

export const debugApi = {
  info: async (): Promise<ApiResponse<any>> => {
    const res = await api.get<ApiResponse<any>>('/debug')
    return res.data
  },

  logs: async (): Promise<ApiResponse<string>> => {
    const res = await api.get<ApiResponse<string>>('/logs')
    return res.data
  },
}
