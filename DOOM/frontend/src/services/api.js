// frontend/src/services/api.js
import axios from 'axios'
const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000'

export async function uploadFile(file) {
  const form = new FormData()
  form.append('file', file)
  const res = await axios.post(`${API_BASE}/upload`, form, { headers: { 'Content-Type': 'multipart/form-data' } })
  return res.data
}

export async function getData(session_id, limit=500) {
  const res = await axios.get(`${API_BASE}/data`, { params: { session_id, limit } })
  return res.data
}

export async function drill(session_id, column, value) {
  const res = await axios.get(`${API_BASE}/drill`, { params: { session_id, column, value } })
  return res.data
}

export async function chat(session_id, question) {
  const res = await axios.post(`${API_BASE}/chat`, null, { params: { session_id, question } })
  return res.data
}
