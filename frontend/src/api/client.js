/**
 * Central API client for WasteLess React frontend.
 * Strictly reads VITE_API_BASE_URL from env (NO API keys in React!).
 * All KPIs, charts, tables, predictions, reports, and RAG responses come live from FastAPI.
 */

const RAW_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'
export const API_BASE_URL = RAW_BASE.replace(/\/+$/, '')

export function buildFilterParams(filters = {}, extra = {}) {
  const params = new URLSearchParams()
  const merged = { ...filters, ...extra }
  Object.entries(merged).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== '') {
      params.set(key, String(value))
    }
  })
  return params.toString()
}

async function requestJson(path, options = {}) {
  const url = `${API_BASE_URL}${path}`
  const response = await fetch(url, {
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options,
  })
  if (!response.ok) {
    let detail = `Request failed (${response.status})`
    try {
      const body = await response.json()
      if (body?.detail) {
        detail = typeof body.detail === 'string' ? body.detail : JSON.stringify(body.detail)
      }
    } catch {
      // keep default message
    }
    throw new Error(detail)
  }
  return response.json()
}

export function fetchHealth() {
  return requestJson('/health')
}

export function fetchFilters() {
  return requestJson('/api/filters')
}

export function fetchSummary(filters = {}) {
  const qs = buildFilterParams(filters)
  return requestJson(`/api/summary${qs ? `?${qs}` : ''}`)
}

export function fetchData(filters = {}, options = {}) {
  const qs = buildFilterParams(filters, options)
  return requestJson(`/api/data${qs ? `?${qs}` : ''}`)
}

export function fetchEda(filters = {}) {
  const qs = buildFilterParams(filters)
  return requestJson(`/api/eda${qs ? `?${qs}` : ''}`)
}

export function fetchModelInfo() {
  return requestJson('/api/model-info')
}

export function postPredict(payload) {
  return requestJson('/api/predict', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export function postAssistant(question) {
  return requestJson('/api/assistant', {
    method: 'POST',
    body: JSON.stringify({ question }),
  })
}

export function getReportDownloadUrl(filters = {}, format = 'md') {
  const qs = buildFilterParams(filters, { format })
  return `${API_BASE_URL}/api/report/download?${qs}`
}
