// src/components/ScriptEditor.jsx
import { useState } from 'react'
import { approveScript } from '../api'

export default function ScriptEditor({ postId, scriptData, onApproved }) {
  const [loading, setLoading] = useState(false)

  const handleApprove = async () => {
    setLoading(true)
    try {
      await approveScript(postId)
      onApproved()
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <h2>Script & Metadata TikTok</h2>

      <div
        style={{ background: '#f9f9f9', padding: 16, borderRadius: 8, marginBottom: 16 }}
      >
        <p>
          <strong>Tiêu đề:</strong> {scriptData.title}
        </p>
        <p>
          <strong>Hook:</strong> {scriptData.hook_text}
        </p>
        <p>
          <strong>Caption:</strong> {scriptData.caption}
        </p>
        <p>
          <strong>Hashtags:</strong> {scriptData.hashtags?.join(' ')}
        </p>
      </div>

      <h3>Preview Slides ({scriptData.slides?.length} slides)</h3>
      <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginBottom: 16 }}>
        {scriptData.slides?.map((s) => (
          <div
            key={s.slide_number}
            style={{
              border: '1px solid #ddd',
              borderRadius: 6,
              padding: 10,
              width: 160,
              minHeight: 80,
            }}
          >
            <strong style={{ fontSize: 12 }}>Slide {s.slide_number}</strong>
            <p style={{ fontSize: 11, fontWeight: 'bold', margin: '4px 0' }}>
              {s.slide_title}
            </p>
            {s.slide_bullets?.slice(0, 2).map((b, i) => (
              <p key={i} style={{ fontSize: 10, color: '#555', margin: '2px 0' }}>
                • {b}
              </p>
            ))}
          </div>
        ))}
      </div>

      <button onClick={handleApprove} disabled={loading}>
        {loading ? 'Đang xử lý...' : 'Duyệt & Tạo ảnh →'}
      </button>
    </div>
  )
}
