import axios from 'axios'

const BASE = (typeof import.meta !== 'undefined' && (import.meta as any).env?.VITE_API_URL) || 'http://localhost:9090'

export const api = axios.create({
  baseURL: BASE,
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
})

export const fetchProblems = (params: Record<string, any>) =>
  api.get('/problems/', { params }).then(r => r.data)

export const fetchProblem = (slug: string) =>
  api.get(`/problems/${slug}`).then(r => r.data)

export const fetchTopics = () =>
  api.get('/problems/topics').then(r => r.data)

export const fetchStats = () =>
  api.get('/problems/stats').then(r => r.data)

export const getHint = (payload: object) =>
  api.post('/ai/hint', payload).then(r => r.data)

export const reviewCode = (payload: object) =>
  api.post('/ai/review', payload).then(r => r.data)

export const explainConcept = (concept: string, context?: string) =>
  api.post('/ai/explain-concept', null, { params: { concept, context } }).then(r => r.data)

export const neuroAdapt = (payload: object) =>
  api.post('/ai/neuro-adapt', payload).then(r => r.data)

export const runCode = (payload: object) =>
  api.post('/submissions/run', payload).then(r => r.data)

export const submitSolution = (payload: object) =>
  api.post('/submissions/submit', payload).then(r => r.data)
