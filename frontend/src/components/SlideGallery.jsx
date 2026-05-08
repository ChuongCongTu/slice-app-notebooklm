// src/components/SlideGallery.jsx
import { getSlideImageUrl, markPosted } from '../api'

export default function SlideGallery({ postId, slides, post }) {
  const handleMarkPosted = async () => {
    await markPosted(postId)
    alert('Đã đánh dấu là đã đăng!')
  }

  const handleDownloadAll = () => {
    slides.forEach((slide) => {
      if (!slide.has_image) return
      const a = document.createElement('a')
      a.href = getSlideImageUrl(postId, slide.slide_number)
      a.download = `slide_${slide.slide_number}.png`
      document.body.appendChild(a)
      a.click()
      document.body.removeChild(a)
    })
  }

  return (
    <div>
      <h2>Gallery — {slides.length} slides</h2>

      <div
        style={{ background: '#f9f9f9', padding: 16, borderRadius: 8, marginBottom: 16 }}
      >
        <p>
          <strong>{post.title}</strong>
        </p>
        <p style={{ color: '#666' }}>{post.caption}</p>
        <p style={{ color: '#888', fontSize: 13 }}>{post.hashtags?.join(' ')}</p>
      </div>

      <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap', marginBottom: 20 }}>
        {slides.map((slide) => (
          <div key={slide.slide_number} style={{ textAlign: 'center' }}>
            {slide.has_image ? (
              <img
                src={getSlideImageUrl(postId, slide.slide_number)}
                alt={`Slide ${slide.slide_number}`}
                style={{
                  width: 180,
                  height: 101,
                  objectFit: 'cover',
                  border: '1px solid #ddd',
                  borderRadius: 4,
                }}
              />
            ) : (
              <div
                style={{
                  width: 180,
                  height: 101,
                  background: '#eee',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  borderRadius: 4,
                }}
              >
                <span style={{ color: '#999', fontSize: 12 }}>Chưa có ảnh</span>
              </div>
            )}
            <p style={{ fontSize: 11, marginTop: 4 }}>
              {slide.slide_number}. {slide.slide_title}
            </p>
          </div>
        ))}
      </div>

      <div style={{ display: 'flex', gap: 8 }}>
        <button onClick={handleDownloadAll}>Tải xuống tất cả</button>
        <button
          onClick={handleMarkPosted}
          style={{
            background: '#2ecc71',
            color: 'white',
            border: 'none',
            padding: '8px 16px',
            borderRadius: 4,
            cursor: 'pointer',
          }}
        >
          Đã đăng ✓
        </button>
      </div>
    </div>
  )
}
