// src/components/ResearchBrief.jsx
import { useState } from 'react'
import { updateResearch, approveResearch } from '../api'

export default function ResearchBrief({ postId, brief, onApproved }) {
  const [data, setData] = useState(brief)
  const [saving, setSaving] = useState(false)

  const handleChange = (field, value) =>
    setData((d) => ({ ...d, [field]: value }))

  const handleApprove = async () => {
    setSaving(true)
    try {
      await updateResearch(postId, data)
      await approveResearch(postId)
      onApproved()
    } finally {
      setSaving(false)
    }
  }

  const fields = [
    { key: 'context_pain', label: '1. Bối cảnh & Nỗi đau' },
    { key: 'solution', label: '2. Giải pháp & Tư duy mới' },
    { key: 'data_evidence', label: '3. Dữ liệu & Bằng chứng' },
    { key: 'call_to_action', label: '4. Hành động (CTA)' },
  ]

  return (
    <div>
      <h2>Research Brief</h2>
      {fields.map((f) => (
        <div key={f.key} style={{ marginBottom: 16 }}>
          <label style={{ fontWeight: 'bold' }}>{f.label}</label>
          <textarea
            value={data[f.key] || ''}
            onChange={(e) => handleChange(f.key, e.target.value)}
            rows={5}
            style={{ width: '100%', padding: 8, marginTop: 4, boxSizing: 'border-box' }}
          />
        </div>
      ))}
      <button onClick={handleApprove} disabled={saving}>
        {saving ? 'Đang lưu...' : 'Duyệt & Tiếp →'}
      </button>
    </div>
  )
}
