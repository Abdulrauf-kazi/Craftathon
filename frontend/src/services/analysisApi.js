import axios from 'axios'
import { API_BASE_URL } from '../config'

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 20000,
})

export async function fetchAnalysis(jobId) {
  const { data } = await api.get('/analysis', {
    params: jobId ? { job_id: jobId } : undefined,
  })
  return data
}

export async function uploadVideo(file) {
  const formData = new FormData()
  formData.append('file', file)

  const { data } = await api.post('/upload', formData)

  return data
}

export async function fetchProcessingFrames(jobId) {
  const { data } = await api.get('/processing/frames', {
    params: jobId ? { job_id: jobId } : undefined,
  })
  return data
}

export async function askAnalysisChat(question, options = {}) {
  const { data } = await api.post('/chat', {
    question,
    timestamp: options.timestamp,
    job_id: options.jobId,
  })
  return data
}

export async function submitSuggestionFeedback(timestamp, feedback) {
  const { data } = await api.post('/feedback', { timestamp, feedback })
  return data
}
