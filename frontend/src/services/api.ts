
const API_URL =
  import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

export async function getMatches() {
  const response = await fetch(`${API_URL}/api/matches`)
  if (!response.ok) throw new Error('Failed to fetch matches')
  return response.json()
}

export async function getCommentary() {
  const response = await fetch(`${API_URL}/api/commentary`)
  if (!response.ok) throw new Error('Failed to generate commentary')
  return response.json()
}

export async function askMatchAI(question: string) {
  const response = await fetch(`${API_URL}/api/ask-match`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question }),
  })
  if (!response.ok) throw new Error('Failed to get AI answer')
  return response.json()
}

export async function getLeaderboard() {
  const response = await fetch(`${API_URL}/api/leaderboard`)
  if (!response.ok) throw new Error('Failed to fetch leaderboard')
  return response.json()
}

export async function signup(name: string, email: string, password: string) {
  const response = await fetch(`${API_URL}/api/auth/signup`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ name, email, password }),
  })

  const data = await response.json()
  if (!response.ok) throw new Error(data.detail || 'Signup failed')

  localStorage.setItem('token', data.token)
  localStorage.setItem('user', JSON.stringify(data.user))
  return data
}

export async function login(email: string, password: string) {
  const response = await fetch(`${API_URL}/api/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password }),
  })

  const data = await response.json()
  if (!response.ok) throw new Error(data.detail || 'Login failed')

  localStorage.setItem('token', data.token)
  localStorage.setItem('user', JSON.stringify(data.user))
  return data
}

export async function submitPrediction(
  innings: number,
  over: number,
  bucket: string
) {
  const token = localStorage.getItem('token')

  const response = await fetch(`${API_URL}/api/predictions`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify({ innings, over, bucket }),
  })

  const data = await response.json()
  if (!response.ok) throw new Error(data.detail || 'Prediction failed')
  return data
}

export async function getMyPredictions() {
  const token = localStorage.getItem('token')

  const response = await fetch(`${API_URL}/api/predictions/mine`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  })

  const data = await response.json()
  if (!response.ok) throw new Error(data.detail || 'Failed to fetch predictions')
  return data
}
