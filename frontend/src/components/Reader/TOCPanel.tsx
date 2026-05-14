import React, { useEffect, useState } from 'react'
import { Tree, Spin, Empty, message } from 'antd'
import { bookApi } from '../../api'
import type { TocEntry } from '../../types'

interface TOCPanelProps {
  bookId: string
  format: string
  onNavigate?: (href: string) => void
  visible: boolean
}

const TOCPanel: React.FC<TOCPanelProps> = ({ bookId, format, onNavigate, visible }) => {
  const [tocEntries, setTocEntries] = useState<TocEntry[]>([])
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    if (!visible || format !== 'epub') return
    loadToc()
  }, [visible, bookId, format])

  const loadToc = async () => {
    setLoading(true)
    try {
      const res = await bookApi.getEpubToc(bookId)
      if (res.success && res.data) setTocEntries(res.data)
      else setTocEntries([])
    } catch { message.error('目录加载失败'); setTocEntries([]) }
    setLoading(false)
  }

  const treeData = tocEntries.map((entry) => ({
    title: entry.label,
    key: entry.id,
    isLeaf: true,
    href: entry.href
  }))

  const handleSelect = (_: any, info: any) => {
    if (info.node?.href) onNavigate?.(info.node.href)
  }

  if (format !== 'epub') return <Empty description="此格式不支持目录" />
  if (loading) return <div style={{ textAlign: 'center', padding: 40 }}><Spin /></div>
  if (tocEntries.length === 0) return <Empty description="未检测到目录结构" />

  return (
    <div style={{ padding: '8px 0' }}>
      <Tree treeData={treeData} onSelect={handleSelect} defaultExpandAll style={{ fontSize: 13 }} />
    </div>
  )
}

export default TOCPanel
