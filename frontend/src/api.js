// src/api.js
import axios from 'axios'

const api = axios.create({ baseURL: 'http://localhost:8000/api' })

export const createPost = (topic, target_audience) =>
  api.post('/posts', { topic, target_audience }).then(r => r.data)

export const listPosts = () =>
  api.get('/posts').then(r => r.data)

export const getPost = (id) =>
  api.get(`/posts/${id}`).then(r => r.data)

export const generateResearch = (id) =>
  api.post(`/posts/${id}/research`).then(r => r.data)

export const updateResearch = (id, data) =>
  api.patch(`/posts/${id}/research`, data).then(r => r.data)

export const approveResearch = (id) =>
  api.post(`/posts/${id}/research/approve`)

export const generateScript = (id) =>
  api.post(`/posts/${id}/script`).then(r => r.data)

export const approveScript = (id) =>
  api.post(`/posts/${id}/script/approve`)

export const startGenerate = (id) =>
  api.post(`/posts/${id}/generate`).then(r => r.data)

export const listSlides = (id) =>
  api.get(`/posts/${id}/slides`).then(r => r.data)

export const getSlideImageUrl = (id, slideNum) =>
  `http://localhost:8000/api/posts/${id}/slides/${slideNum}/image`

export const schedulePost = (id, scheduled_at) =>
  api.patch(`/posts/${id}/schedule`, { scheduled_at })

export const markPosted = (id) =>
  api.patch(`/posts/${id}/mark-posted`)
