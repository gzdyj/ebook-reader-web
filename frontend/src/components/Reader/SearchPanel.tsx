import React, { useState, useCallback, useRef, useEffect } from 'react'
import { Input, List, Empty, Spin, Tag, Typography, message, Button, Space } from 'antd'
import { SearchOutlined } from '@ant-design/icons'
import { bookApi } from '../../api'
import type { SearchResult } from '../../types'

const { Text } = Typography

interface SearchPanelProps {
  bookId: string
  format: string
  visible: boolean
  onNavigate?: (result: SearchResult) => void
}

const SearchPanel: React.FC<SearchPanelProps> = ({ bookId, format, visible, onNavigate }) => {
  const [keyword, setKeyword] = useState('')
  const [results, setResults] = useState<SearchResult[]>([])
  const [loading, setLoading] = useState(false)
  const [searched, setSearched] = useState(false)
  const searchTimerRef = useRef<number>()

  const doSearch = useCallback(async (kw: string) => {
    if (!kw.trim()) { setResults([]); setSearched(false); return }
    setLoading(true); setSearched(true)
    try {
      const res = await bookApi.search(bookId, kw.trim())
      if (res.success && res.data) setResults(res.data)
      else setResults([])
    } catch { message.error('搜索失败'); setResults([]) }
    setLoading(false)
  }, [bookId])

  const handleSearch = (value: string) => {
    setKeyword(value)
    if (searchTimerRef.current) clearTimeout(searchTimerRef.current)
    searchTimerRef.current = window.setTimeout(() => doSearch(value), 300)
  }

  useEffect(() => () => { if (searchTimerRef.current) clearTimeout(searchTimerRef.current) }, [])

  const handleClear = () => { setKeyword(''); setResults([]); setSearched(false) }

  const highlightText = (text: string) => {
    if (!keyword.trim()) return text
    const cleaned = keyword.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
    const parts = text.split(new RegExp(`(${cleaned})`, 'gi'))
    return parts.map((part, i) =>
      part.toLowerCase() === keyword.toLowerCase()
        ? <span key={i} style={{ background: '#ffd666', padding: '0 2px', borderRadius: 2 }}>{part}</span>
        : part
    )
  }

  if (format === 'pdf') {
    return <div><Empty description="PDF 搜索需要使用右上角的选中文本添加批注功能" /><Text type="secondary" style={{ fontSize: 12, display: 'block', marginTop: 8 }}>或使用 TXT/EPUB 格式的图书将会支持全文搜索</Text></div>
  }

  return (
    <div>
      <Space style={{ width: '100%', marginBottom: 12 }}>
        <Input.Search placeholder="输入关键词搜索..." value={keyword} onChange={e => handleSearch(e.target.value)} onSearch={doSearch} enterButton={<SearchOutlined />} style={{ flex: 1 }} allowClear />
        {searched && <Button size="small" onClick={handleClear}>清空</Button>}
      </Space>
      {loading && <div style={{ textAlign: 'center', padding: 40 }}><Spin tip="搜索中..." /></div>}
      {!loading && !searched && <Empty description="输入关键词搜索全文" />}
      {!loading && searched && results.length === 0 && <Empty description="未找到匹配结果" />}
      {!loading && searched && results.length > 0 && (
        <div>
          <Text type="secondary" style={{ marginBottom: 8, display: 'block' }}>找到 {results.length} 个结果</Text>
          <List dataSource={results} renderItem={(item) => (
            <List.Item style={{ cursor: 'pointer', padding: '8px 12px', borderRadius: 4 }}
              onMouseEnter={e => (e.currentTarget.style.background = '#f5f5f5')}
              onMouseLeave={e => (e.currentTarget.style.background = 'transparent')}
              onClick={() => onNavigate?.(item)}>
              <div style={{ width: '100%' }}>
                <div style={{ marginBottom: 4 }}>
                  <Text style={{ fontSize: 12, color: '#666' }}>
                    #{(item.offset ?? item.chapterIndex ?? 0) + 1}
                    {item.cfi && <Tag style={{ marginLeft: 4, fontSize: 10 }}>EPUB</Tag>}
                  </Text>
                </div>
                <Text style={{ fontSize: 13, lineHeight: 1.6 }}>{highlightText(item.context.substring(0, 150))}</Text>
                {item.context.length > 150 && <Text type="secondary">...</Text>}
              </div>
            </List.Item>
          )} />
        </div>
      )}
    </div>
  )
}

export default SearchPanel
