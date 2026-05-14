import React, { useEffect, useRef } from 'react'
import { Routes, Route, useNavigate, useLocation } from 'react-router-dom'
import { Layout, Menu, ConfigProvider, theme as antTheme } from 'antd'
import {
  BookOutlined,
  ReadOutlined,
  SettingOutlined,
  ImportOutlined,
  ExportOutlined
} from '@ant-design/icons'
import BookshelfPage from './pages/BookshelfPage'
import ReaderPage from './pages/ReaderPage'
import SettingsPage from './pages/SettingsPage'
import { useBookStore, useCategoryStore, useSettingsStore } from './store'
import { bookApi, dataApi } from './api'

const { Sider, Content } = Layout

const App: React.FC = () => {
  const navigate = useNavigate()
  const location = useLocation()
  const fetchBooks = useBookStore((s) => s.fetchBooks)
  const fetchCategories = useCategoryStore((s) => s.fetchCategories)
  const { settings, fetchSettings } = useSettingsStore()
  const fileInputRef = useRef<HTMLInputElement>(null)

  useEffect(() => {
    fetchSettings()
    fetchCategories()
    fetchBooks()
  }, [])

  const currentTheme = settings.theme

  const menuItems = [
    {
      key: '/',
      icon: <BookOutlined />,
      label: '书架'
    },
    {
      key: '/settings',
      icon: <SettingOutlined />,
      label: '设置'
    }
  ]

  const selectedKey = location.pathname === '/' ? '/' :
    location.pathname.startsWith('/reader') ? '' :
    location.pathname

  const isReader = location.pathname.startsWith('/reader')

  const handleImportClick = () => {
    fileInputRef.current?.click()
  }

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files
    if (!files || files.length === 0) return
    const fileList = Array.from(files)
    try {
      const res = await bookApi.upload(fileList)
      if (res.success && res.data && res.data.length > 0) {
        fetchBooks()
      }
    } catch (err: any) {
      console.error('导入失败:', err)
    }
    e.target.value = ''
  }

  const handleExportData = async () => {
    await dataApi.export()
  }

  const handleImportData = () => {
    const input = document.createElement('input')
    input.type = 'file'
    input.accept = '.json'
    input.onchange = async (e: any) => {
      const file = e.target.files?.[0]
      if (!file) return
      await dataApi.import(file)
      fetchBooks()
    }
    input.click()
  }

  if (isReader) {
    return (
      <Routes>
        <Route path="/reader/:id" element={<ReaderPage />} />
      </Routes>
    )
  }

  return (
    <ConfigProvider
      theme={{
        algorithm: currentTheme === 'dark' ? antTheme.darkAlgorithm : antTheme.defaultAlgorithm
      }}
    >
      <Layout style={{ height: '100vh' }}>
        <Sider width={200} theme={currentTheme === 'dark' ? 'dark' : 'light'}>
          <div style={{
            height: 64,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            borderBottom: '1px solid rgba(0,0,0,0.06)',
            fontWeight: 'bold',
            fontSize: 18,
            color: currentTheme === 'dark' ? '#fff' : '#1677ff'
          }}>
            <ReadOutlined style={{ marginRight: 8 }} />
            图书阅读器
          </div>
          <Menu
            mode="inline"
            selectedKeys={[selectedKey || '/']}
            items={[
              ...menuItems,
              { type: 'divider' },
              {
                key: 'import',
                icon: <ImportOutlined />,
                label: '导入图书',
                onClick: handleImportClick
              },
              {
                key: 'export',
                icon: <ExportOutlined />,
                label: '导出数据',
                onClick: handleExportData
              },
              {
                key: 'import-data',
                icon: <ImportOutlined />,
                label: '导入数据',
                onClick: handleImportData
              }
            ]}
            onClick={({ key }) => {
              if (key === 'import' || key === 'export' || key === 'import-data') return
              navigate(key)
            }}
            style={{ borderRight: 0 }}
          />
        </Sider>
        <Layout>
          <Content style={{
            padding: 0,
            overflow: 'auto',
            background: currentTheme === 'dark' ? '#141414' : '#f5f5f5'
          }}>
            <Routes>
              <Route path="/" element={<BookshelfPage />} />
              <Route path="/settings" element={<SettingsPage />} />
            </Routes>
          </Content>
        </Layout>
      </Layout>
      {/* Hidden file input for book import */}
      <input
        ref={fileInputRef}
        type="file"
        accept=".pdf,.epub,.txt"
        multiple
        style={{ display: 'none' }}
        onChange={handleFileChange}
      />
    </ConfigProvider>
  )
}

export default App
