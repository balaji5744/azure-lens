const BASE = 'http://localhost:8000'

function getToken(): string | null {
  return localStorage.getItem('token')
}

function authHeaders(): Record<string, string> {
  const token = getToken()
  return token ? { Authorization: `Bearer ${token}` } : {}
}

async function request(path: string, options: RequestInit = {}) {
  const res = await fetch(`${BASE}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...authHeaders(),
      ...(options.headers || {}),
    },
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || 'Request failed')
  }
  return res.json()
}

export const api = {
  signup: (email: string, password: string) =>
    request('/api/auth/signup', { method: 'POST', body: JSON.stringify({ email, password }) }),

  login: (email: string, password: string) =>
    request('/api/auth/login', { method: 'POST', body: JSON.stringify({ email, password }) }),

  getResourceGroups: () => request('/api/resource-groups'),

  analyze: (resource_group: string) =>
    request('/api/analyze', { method: 'POST', body: JSON.stringify({ resource_group }) }),

  getAnalysis: (id: number) => request(`/api/analysis/${id}`),

  getHistory: () => request('/api/history'),
}

export function connectProgressWs(
  analysisId: number,
  onMessage: (msg: string) => void,
  onDone: () => void
): WebSocket {
  const ws = new WebSocket(`ws://localhost:8000/ws/progress/${analysisId}`)
  ws.onmessage = (e) => {
    onMessage(e.data)
    if (e.data === 'Analysis complete' || e.data.startsWith('Error:')) {
      onDone()
    }
  }
  return ws
}
