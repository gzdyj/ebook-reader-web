import { create } from 'zustand'
import type { Bookmark, Annotation } from '../types'
import { bookmarkApi, annotationApi } from '../api'

// ============ 书签 Store ============

interface BookmarkStore {
  bookmarks: Bookmark[]
  fetchBookmarks: (bookId: string) => Promise<void>
  addBookmark: (bookmark: Omit<Bookmark, 'id' | 'createdAt'>) => Promise<boolean>
  removeBookmark: (id: string) => Promise<void>
}

export const useBookmarkStore = create<BookmarkStore>((set) => ({
  bookmarks: [],

  fetchBookmarks: async (bookId) => {
    try {
      const res = await bookmarkApi.list(bookId)
      if (res.success) {
        set({ bookmarks: res.data! })
      }
    } catch (e) {
      console.error('获取书签失败:', e)
    }
  },

  addBookmark: async (bookmark) => {
    try {
      const res = await bookmarkApi.add(bookmark)
      if (res.success) {
        set((state) => ({ bookmarks: [res.data!, ...state.bookmarks] }))
        return true
      }
    } catch (e) {
      console.error('添加书签失败:', e)
    }
    return false
  },

  removeBookmark: async (id) => {
    try {
      await bookmarkApi.delete(id)
      set((state) => ({ bookmarks: state.bookmarks.filter((b) => b.id !== id) }))
    } catch (e) {
      console.error('删除书签失败:', e)
    }
  }
}))

// ============ 笔记 Store ============

interface AnnotationStore {
  annotations: Annotation[]
  fetchAnnotations: (bookId: string) => Promise<void>
  addAnnotation: (annotation: Omit<Annotation, 'id' | 'createdAt' | 'updatedAt'>) => Promise<boolean>
  removeAnnotation: (id: string) => Promise<void>
}

export const useAnnotationStore = create<AnnotationStore>((set) => ({
  annotations: [],

  fetchAnnotations: async (bookId) => {
    try {
      const res = await annotationApi.list(bookId)
      if (res.success) {
        set({ annotations: res.data! })
      }
    } catch (e) {
      console.error('获取笔记失败:', e)
    }
  },

  addAnnotation: async (annotation) => {
    try {
      const res = await annotationApi.add(annotation)
      if (res.success) {
        set((state) => ({ annotations: [res.data!, ...state.annotations] }))
        return true
      }
    } catch (e) {
      console.error('添加笔记失败:', e)
    }
    return false
  },

  removeAnnotation: async (id) => {
    try {
      await annotationApi.delete(id)
      set((state) => ({ annotations: state.annotations.filter((a) => a.id !== id) }))
    } catch (e) {
      console.error('删除笔记失败:', e)
    }
  }
}))
