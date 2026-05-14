import { create } from 'zustand'
import type { AppSettings } from '../types'
import { settingsApi } from '../api'

interface SettingsStore {
  settings: AppSettings
  loading: boolean
  fetchSettings: () => Promise<void>
  saveSetting: (key: string, value: any) => Promise<void>
  updateSettings: (partial: Partial<AppSettings>) => void
  resetToDefaults: () => Promise<void>
}

export const useSettingsStore = create<SettingsStore>((set, get) => ({
  settings: {
    theme: 'light',
    fontSize: 16,
    fontFamily: 'default',
    lineHeight: 1.8,
    pageWidth: 'medium',
    backgroundBrightness: 0.85,
    autoScrollSpeed: 0,
    language: 'zh-CN',
    exportPath: ''
  },
  loading: false,

  fetchSettings: async () => {
    set({ loading: true })
    try {
      const res = await settingsApi.get()
      if (res.success && res.data) {
        set({ settings: { ...get().settings, ...res.data } })
      }
    } catch (e) {
      console.error('获取设置失败:', e)
    } finally {
      set({ loading: false })
    }
  },

  saveSetting: async (key, value) => {
    try {
      await settingsApi.save(key, value)
      set((state) => ({
        settings: { ...state.settings, [key]: value }
      }))
    } catch (e) {
      console.error('保存设置失败:', e)
    }
  },

  updateSettings: (partial) => {
    set((state) => ({
      settings: { ...state.settings, ...partial }
    }))
  },

  resetToDefaults: async () => {
    const defaults: AppSettings = {
      theme: 'light',
      fontSize: 16,
      fontFamily: 'default',
      lineHeight: 1.8,
      pageWidth: 'medium',
      backgroundBrightness: 0.85,
      autoScrollSpeed: 0,
      language: 'zh-CN',
      exportPath: ''
    }
    try {
      for (const [key, value] of Object.entries(defaults)) {
        await settingsApi.save(key, value)
      }
      set({ settings: defaults })
    } catch (e) {
      console.error('重置设置失败:', e)
    }
  }
}))
