const API_BASE = (import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000').replace(/\/$/, '')

// The free API host sleeps after 15 idle minutes and needs up to about a minute to wake.
const WAKE_TIMEOUT_MS = 90_000
const ATTEMPT_TIMEOUT_MS = 20_000
const RETRY_DELAY_MS = 4_000
const WAKING_STATUSES = new Set([502, 503, 504])

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms))

async function fetchOnce(url, options) {
  const controller = new AbortController()
  const timer = setTimeout(() => controller.abort(), ATTEMPT_TIMEOUT_MS)
  try {
    return await fetch(url, { ...options, signal: controller.signal })
  } finally {
    clearTimeout(timer)
  }
}

// Retries while the server is starting up. onWaking() is called once, the first time a retry is needed.
async function fetchWithWake(url, options = {}, onWaking = () => {}) {
  const started = Date.now()
  let notified = false
  while (true) {
    try {
      const response = await fetchOnce(url, options)
      if (!WAKING_STATUSES.has(response.status)) return response
    } catch {
      // network error or timeout: the server is probably still starting
    }
    if (Date.now() - started > WAKE_TIMEOUT_MS) {
      throw new Error('The prediction server is not responding. Please try again in a minute.')
    }
    if (!notified) {
      notified = true
      onWaking()
    }
    await sleep(RETRY_DELAY_MS)
  }
}

async function parseError(response) {
  if (response.status === 429) return 'Too many predictions in a short time. Please wait a minute and try again.'
  try {
    const body = await response.json()
    if (Array.isArray(body.detail)) {
      return body.detail.map((item) => `${item.loc?.at(-1) || 'input'}: ${item.msg}`).join('; ')
    }
    return body.detail || `Prediction failed (${response.status})`
  } catch {
    return `Prediction failed (${response.status})`
  }
}

export async function checkHealth(onWaking) {
  const response = await fetchWithWake(`${API_BASE}/health`, {}, onWaking)
  if (!response.ok) throw new Error('Backend is unavailable')
  return response.json()
}

export async function predict(values, onWaking) {
  const response = await fetchWithWake(
    `${API_BASE}/predict`,
    {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(values),
    },
    onWaking,
  )
  if (!response.ok) throw new Error(await parseError(response))
  return response.json()
}
