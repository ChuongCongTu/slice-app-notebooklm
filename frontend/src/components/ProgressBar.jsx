// src/components/ProgressBar.jsx
import { useEffect, useState } from 'react'

const STEP_LABELS = {
  starting: 'Đang khởi động...',
  notebooklm_creating_notebook: 'Tạo NotebookLM notebook...',
  notebooklm_adding_source: 'Thêm nội dung vào notebook...',
  notebooklm_generating_slides: 'NotebookLM đang tạo slides...',
  converting_pdf_to_images: 'Chuyển PDF sang ảnh...',
  saving_to_database: 'Lưu ảnh vào database...',
  completed: 'Hoàn tất!',
  waiting: 'Đang chờ...',
}

export default function ProgressBar({ postId, onCompleted }) {
  const [state, setState] = useState({ step: 'starting', progress: 0, done: false })

  useEffect(() => {
    const es = new EventSource(
      `http://localhost:8000/api/posts/${postId}/status`
    )
    es.onmessage = (e) => {
      const data = JSON.parse(e.data)
      setState(data)
      if (data.done) {
        es.close()
        if (data.progress === 100) onCompleted()
      }
    }
    es.onerror = () => es.close()
    return () => es.close()
  }, [postId])

  const label = STEP_LABELS[state.step] || state.step
  const isError = state.progress < 0

  return (
    <div style={{ textAlign: 'center', padding: 40 }}>
      <h2>Đang tạo slide...</h2>
      <p style={{ color: '#666' }}>{label}</p>
      <div
        style={{
          background: '#eee',
          borderRadius: 8,
          height: 20,
          margin: '16px auto',
          maxWidth: 400,
        }}
      >
        <div
          style={{
            background: isError ? '#e74c3c' : '#2ecc71',
            width: `${Math.max(0, state.progress)}%`,
            height: '100%',
            borderRadius: 8,
            transition: 'width 0.5s',
          }}
        />
      </div>
      <p style={{ fontWeight: 'bold' }}>
        {isError ? 'Lỗi' : `${state.progress}%`}
      </p>
      {isError && (
        <p style={{ color: '#e74c3c', fontSize: 13 }}>{state.step}</p>
      )}
    </div>
  )
}
