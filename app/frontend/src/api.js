const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

async function parseError(response) {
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

export async function checkHealth() {
  const response = await fetch(`${API_BASE}/health`)
  if (!response.ok) throw new Error('Backend is unavailable')
  return response.json()
}

export async function predict(values) {
  let response
  try {
    response = await fetch(`${API_BASE}/predict`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(values),
    })
  } catch {
    throw new Error('Cannot connect to the ML backend. Start the FastAPI server on port 8000.')
  }

  if (!response.ok) throw new Error(await parseError(response))
  return response.json()
}
