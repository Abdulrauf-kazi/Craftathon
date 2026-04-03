import axios from 'axios'
import { API_BASE_URL } from '../config'

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 20000,
})

export async function fetchAnalysis() {
  const { data } = await api.get('/analysis')
  return data
}

export async function uploadVideo(file) {
  const formData = new FormData()
  formData.append('file', file)

  const { data } = await api.post('/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })

  return data
}

export async function submitSuggestionFeedback(timestamp, feedback) {
  const { data } = await api.post('/feedback', { timestamp, feedback })
  return data
}
