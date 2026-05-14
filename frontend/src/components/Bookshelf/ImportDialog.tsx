import React, { useState, useCallback, useRef } from 'react'
import { Modal, Button, Typography, message } from 'antd'
import { InboxOutlined, FileAddOutlined } from '@ant-design/icons'
import { useBookStore } from '../../store'
import { bookApi } from '../../api'

const { Text } = Typography

interface ImportDialogProps {
  open: boolean
  onClose: () => void
}

const ImportDialog: React.FC<ImportDialogProps> = ({ open, onClose }) => {
  const [importing, setImporting] = useState(false)
  const [dragOver, setDragOver] = useState(false)
  const fileInputRef = useRef<HTMLInputElement>(null)
  const addBooks = useBookStore((s) => s.addBooks)

  const uploadFiles = async (files: File[]) => {
    const validFiles = files.filter(f => {
      const ext = f.name.split('.').pop()?.toLowerCase()
      const valid = ext && ['pdf', 'epub', 'txt'].includes(ext)
      if (!valid) message.warning(`不支持的文件格式: ${f.name}`)
      return valid
    })
    if (validFiles.length === 0) return

    setImporting(true)
    try {
      const res = await bookApi.upload(validFiles)
      if (res.success && res.data && res.data.length > 0) {
        addBooks(res.data as any)
        message.success(`成功导入 ${res.data.length} 本图书`)
        onClose()
      } else if (res.error) {
        message.error('导入失败: ' + res.error)
      }
    } catch (e: any) {
      message.error('导入失败: ' + e.message)
    } finally {
      setImporting(false)
    }
  }

  const handleFileSelect = useCallback(() => {
    fileInputRef.current?.click()
  }, [])

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files
    if (files && files.length > 0) {
      uploadFiles(Array.from(files))
    }
    e.target.value = ''
  }

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault(); e.stopPropagation(); setDragOver(true)
  }, [])

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault(); e.stopPropagation(); setDragOver(false)
  }, [])

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault(); e.stopPropagation(); setDragOver(false)
    const files = Array.from(e.dataTransfer.files)
    if (files.length > 0) uploadFiles(files)
  }, [])

  return (
    <Modal
      title={<span><FileAddOutlined style={{ marginRight: 8 }} />导入图书</span>}
      open={open}
      onCancel={onClose}
      footer={[
        <Button key="cancel" onClick={onClose}>取消</Button>,
        <Button key="select" type="primary" icon={<FileAddOutlined />} onClick={handleFileSelect} loading={importing}>选择文件</Button>
      ]}
      width={520}
      destroyOnClose
    >
      <div style={{ padding: '16px 0' }}>
        <div
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          style={{
            padding: '40px 0',
            border: `2px dashed ${dragOver ? '#1677ff' : '#d9d9d9'}`,
            borderRadius: 8,
            background: dragOver ? '#e6f4ff' : '#fafafa',
            textAlign: 'center',
            cursor: 'default',
            transition: 'all 0.3s'
          }}
        >
          <p style={{ fontSize: 48, color: dragOver ? '#1677ff' : '#999', marginBottom: 16 }}><InboxOutlined /></p>
          <p style={{ fontSize: 16, color: '#333', marginBottom: 4 }}>{dragOver ? '释放文件以导入' : '将电子书拖拽到此处'}</p>
          <p style={{ fontSize: 13, color: '#999' }}>支持 PDF、EPUB、TXT 格式，可一次拖入多本</p>
        </div>
        <div style={{ marginTop: 16, textAlign: 'center' }}><Text type="secondary">或点击下方按钮选择文件</Text></div>
        <div style={{ marginTop: 12, padding: 12, background: '#fafafa', borderRadius: 6, border: '1px solid #f0f0f0' }}>
          <Text type="secondary" style={{ fontSize: 12 }}><strong>支持的格式：</strong><br />PDF - Adobe 便携文档格式<br />EPUB - 电子出版物格式<br />TXT - 纯文本文件</Text>
        </div>
        <input ref={fileInputRef} type="file" accept=".pdf,.epub,.txt" multiple style={{ display: 'none' }} onChange={handleFileChange} />
      </div>
    </Modal>
  )
}

export default ImportDialog
