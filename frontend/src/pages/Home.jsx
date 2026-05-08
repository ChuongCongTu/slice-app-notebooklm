// src/pages/Home.jsx
import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { listPosts, createPost } from '../api'

const STATUS_LABEL = {
  draft: 'Nháp',
  researching: 'Đang research',
  scripting: 'Đang tạo script',
  generating: 'Đang tạo ảnh',
  ready: 'Sẵn sàng',
  scheduled: 'Đã lên lịch',
  posted: 'Đã đăng',
}

export default function Home() {
  const [posts, setPosts] = useState([])
  const [showCreate, setShowCreate] = useState(false)
  const [topic, setTopic] = useState('')
  const [audience, setAudience] = useState('')
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()

  useEffect(() => {
    listPosts().then(setPosts)
  }, [])

  const handleCreate = async (e) => {
    e.preventDefault()
    if (!topic.trim()) return
    setLoading(true)
    try {
      const post = await createPost(topic, audience)
      navigate(`/posts/${post.id}`)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={{ maxWidth: 800, margin: '0 auto', padding: 24 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h1 style={{ margin: 0 }}>TikTok Content</h1>
        <button onClick={() => setShowCreate(true)}>+ Tạo bài mới</button>
      </div>

      {showCreate && (
        <form
          onSubmit={handleCreate}
          style={{ background: '#f5f5f5', padding: 16, margin: '16px 0', borderRadius: 8 }}
        >
          <div style={{ marginBottom: 12 }}>
            <label>Chủ đề *</label>
            <br />
            <input
              value={topic}
              onChange={(e) => setTopic(e.target.value)}
              placeholder="VD: AI sẽ thay thế lập trình viên"
              style={{ width: '100%', padding: 8, marginTop: 4, boxSizing: 'border-box' }}
              required
            />
          </div>
          <div style={{ marginBottom: 12 }}>
            <label>Đối tượng</label>
            <br />
            <input
              value={audience}
              onChange={(e) => setAudience(e.target.value)}
              placeholder="VD: lập trình viên Việt Nam"
              style={{ width: '100%', padding: 8, marginTop: 4, boxSizing: 'border-box' }}
            />
          </div>
          <button type="submit" disabled={loading}>
            {loading ? 'Đang tạo...' : 'Bắt đầu Research →'}
          </button>
          <button
            type="button"
            onClick={() => setShowCreate(false)}
            style={{ marginLeft: 8 }}
          >
            Hủy
          </button>
        </form>
      )}

      {posts.length === 0 ? (
        <p style={{ color: '#888', marginTop: 24 }}>Chưa có bài nào. Tạo bài đầu tiên!</p>
      ) : (
        <div style={{ marginTop: 16 }}>
          {posts.map((post) => (
            <div
              key={post.id}
              onClick={() => navigate(`/posts/${post.id}`)}
              style={{
                border: '1px solid #ddd',
                borderRadius: 8,
                padding: 16,
                marginBottom: 12,
                cursor: 'pointer',
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                <strong>{post.topic}</strong>
                <span style={{ color: '#666', fontSize: 13 }}>
                  {STATUS_LABEL[post.status] || post.status}
                </span>
              </div>
              {post.title && (
                <p style={{ color: '#444', margin: '4px 0 0', fontSize: 14 }}>{post.title}</p>
              )}
              <small style={{ color: '#999' }}>
                {post.slide_count} slides ·{' '}
                {new Date(post.created_at).toLocaleDateString('vi-VN')}
              </small>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
