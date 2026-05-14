import { create } from 'zustand'
import type { Book, Category } from '../types'
import { bookApi, categoryApi } from '../api'

// ============ 图书 Store ============

interface BookStore {
  books: Book[]
  loading: boolean
  currentBook: Book | null
  fetchBooks: (categoryId?: string) => Promise<void>
  setCurrentBook: (book: Book | null) => void
  addBooks: (books: Book[]) => void
  removeBook: (id: string) => void
  updateBook: (id: string, data: Partial<Book>) => void
}

export const useBookStore = create<BookStore>((set) => ({
  books: [],
  loading: false,
  currentBook: null,

  fetchBooks: async (categoryId?: string) => {
    set({ loading: true })
    try {
      const res = await bookApi.list(categoryId)
      if (res.success) {
        set({ books: res.data! })
      }
    } catch (e) {
      console.error('获取图书列表失败:', e)
    } finally {
      set({ loading: false })
    }
  },

  setCurrentBook: (book) => set({ currentBook: book }),

  addBooks: (newBooks) => {
    set((state) => ({
      books: [...newBooks, ...state.books]
    }))
  },

  removeBook: (id) => {
    set((state) => ({
      books: state.books.filter((b) => b.id !== id)
    }))
  },

  updateBook: (id, data) => {
    set((state) => ({
      books: state.books.map((b) =>
        b.id === id ? { ...b, ...data } : b
      )
    }))
  }
}))

// ============ 分类 Store ============

interface CategoryStore {
  categories: Category[]
  currentCategory: string
  fetchCategories: () => Promise<void>
  setCurrentCategory: (id: string) => void
}

export const useCategoryStore = create<CategoryStore>((set) => ({
  categories: [],
  currentCategory: 'cat-all',

  fetchCategories: async () => {
    try {
      const res = await categoryApi.list()
      if (res.success) {
        set({ categories: res.data! })
      }
    } catch (e) {
      console.error('获取分类失败:', e)
    }
  },

  setCurrentCategory: (id) => set({ currentCategory: id })
}))
