// src/pages/Post.jsx
import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import {
  getPost,
  generateResearch,
  generateScript,
  startGenerate,
  listSlides,
} from '../api'
import ResearchBrief from '../components/ResearchBrief'
import ScriptEditor from '../components/ScriptEditor'
import ProgressBar from '../components/ProgressBar'
import SlideGallery from '../components/SlideGallery'

const STEPS = ['research', 'script', 'generating', 'gallery']

function statusToStep(status) {
  if (['draft', 'researching'].includes(status)) return 'research'
  if (status === 'scripting') return 'script'
  if (status === 'generating') return 'generating'
  return 'gallery'
}

export default function Post() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [post, setPost] = useState(null)
  const [brief, setBrief] = useState(null)
  const [scriptData, setScriptData] = useState(null)
  const [slides, setSlides] = useState([])
  const [step, setStep] = useState('research')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    loadPost()
  }, [id])

  const loadPost = async () => {
    const p = await getPost(id)
    setPost(p)
    const s = statusToStep(p.status)
    setStep(s)
    if (['ready', 'scheduled', 'posted'].includes(p.status)) {
      const sl = await listSlides(id)
      setSlides(sl)
    }
  }

  const handleStartResearch = async () => {
    setLoading(true)
    setError('')
    try {
      const data = await generateResearch(id)
      setBrief(data)
    } catch {
      setError('Lỗi khi gọi Gemini. Kiểm tra GEMINI_API_KEY trong file .env.')
    } finally {
      setLoading(false)
    }
  }

  const handleResearchApproved = async () => {
    setLoading(true)
    setError('')
    try {
      const data = await generateScript(id)
      setScriptData(data)
      setStep('script')
    } catch {
      setError('Lỗi khi tạo script.')
    } finally {
      setLoading(false)
    }
  }

  const handleScriptApproved = async () => {
    setStep('generating')
    await startGenerate(id)
  }

  const handleGenerationCompleted = async () => {
    const sl = await listSlides(id)
    setSlides(sl)
    const p = await getPost(id)
    setPost(p)
    setStep('gallery')
  }

  if (!post) return <div style={{ padding: 24 }}>Đang tải...</div>

  const stepLabels = ['Research', 'Script', 'Tạo ảnh', 'Gallery']

  return (
    <div style={{ maxWidth: 900, margin: '0 auto', padding: 24 }}>
      <button onClick={() => navigate('/')} style={{ marginBottom: 16 }}>
        ← Quay lại
      </button>
      <h1>{post.topic}</h1>

      {/* Step indicator */}
      <div style={{ display: 'flex', gap: 8, marginBottom: 24 }}>
        {stepLabels.map((label, i) => {
          const s = STEPS[i]
          const active = step === s
          const done = STEPS.indexOf(step) > i
          return (
            <div
              key={s}
              style={{
                padding: '6px 14px',
                borderRadius: 20,
                fontSize: 13,
                background: active ? '#2ecc71' : done ? '#a8e6c0' : '#eee',
                fontWeight: active ? 'bold' : 'normal',
              }}
            >
              {label}
            </div>
          )
        })}
      </div>

      {error && (
        <div style={{ color: 'red', marginBottom: 16, padding: 8, background: '#fff0f0', borderRadius: 4 }}>
          {error}
        </div>
      )}

      {step === 'research' && !brief && (
        <div>
          <p>Nhấn để Gemini research chủ đề theo framework skill-script.md.</p>
          <button onClick={handleStartResearch} disabled={loading}>
            {loading ? 'Đang research (có thể mất 30-60 giây)...' : 'Bắt đầu Research →'}
          </button>
        </div>
      )}

      {step === 'research' && brief && (
        <ResearchBrief postId={id} brief={brief} onApproved={handleResearchApproved} />
      )}

      {step === 'script' && scriptData && (
        <ScriptEditor postId={id} scriptData={scriptData} onApproved={handleScriptApproved} />
      )}

      {step === 'generating' && (
        <ProgressBar postId={id} onCompleted={handleGenerationCompleted} />
      )}

      {step === 'gallery' && (
        <SlideGallery postId={id} slides={slides} post={post} />
      )}
    </div>
  )
}
