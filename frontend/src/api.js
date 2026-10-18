const BASE_URL = `http://${window.location.hostname || '127.0.0.1'}:8000`

async function request(path, options = {}) {
  let res
  try {
    res = await fetch(`${BASE_URL}${path}`, {
      headers: { 'Content-Type': 'application/json' },
      ...options,
    })
  } catch {
    throw new Error(
      'Cannot reach the backend. Look at the "Backend" window: wait until it says "Application startup complete", or read the error shown there.'
    )
  }
  const body = await res.json().catch(() => ({}))
  if (!res.ok) {
    throw new Error(body.detail || `Request failed (${res.status})`)
  }
  return body
}

export const api = {
  analyze: (ticker, period = '1y') =>
    request('/api/stocks/analyze', {
      method: 'POST',
      body: JSON.stringify({ ticker, period }),
    }),

  history: (ticker, limit = 180) =>
    request(`/api/stocks/${ticker}/history?limit=${limit}`),

  train: (ticker) =>
    request(`/api/predictions/${ticker}/train`, { method: 'POST' }),

  predict: (ticker) =>
    request(`/api/predictions/${ticker}/predict`, { method: 'POST' }),

  predictionHistory: (ticker) =>
    request(`/api/predictions/${ticker}/history`),

  createAlert: (ticker, email, thresholdPercent) =>
    request('/api/alerts/', {
      method: 'POST',
      body: JSON.stringify({ ticker, email, threshold_percent: thresholdPercent }),
    }),
}
