const apiBase = (import.meta.env.VITE_API_BASE_URL || '').trim().replace(/\/+$/, '')

export const emptyFilters = { genre: '', platform: '', publisher: '', year_from: '', year_to: '' }

export function queryString(values = {}) {
  return new URLSearchParams(Object.entries(values).filter(([, value]) => value !== '' && value != null)).toString()
}

export async function api(path, { signal, body } = {}) {
  const response = await fetch(apiBase + path, {
    signal,
    ...(body === undefined ? {} : { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
  })
  if (!response.headers.get('content-type')?.includes('application/json')) {
    throw new Error('The API did not return JSON. Check VITE_API_BASE_URL and the backend service.')
  }
  const json = await response.json()
  if (!response.ok) {
    const detail = Array.isArray(json.detail) ? json.detail.map(e => e.msg).join('; ') : json.detail
    throw new Error(detail || `Request failed (${response.status}). Is the FastAPI backend running?`)
  }
  return json
}

export const number = n => n == null ? '—' : Number(n).toLocaleString(undefined, { maximumFractionDigits: 2 })
export const millions = n => n == null ? '—' : `${number(n)}M`
