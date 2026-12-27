
const API_URL =
  import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

const WS_URL = API_URL.replace(/^https:/, 'wss:').replace(/^http:/, 'ws:')

export function connectToLiveMatch(
  onBall: (ball: any) => void
) {
  const socket = new WebSocket(
    `${WS_URL}/ws?matchId=demo&since=0`
  )

  socket.onopen = () => {
    console.log('Connected to Krikbuzz Live WebSocket!')
  }

  socket.onmessage = (event) => {
    try {
      const ball = JSON.parse(event.data)
      onBall(ball)
    } catch (error) {
      console.error('Failed to parse WebSocket message:', error)
    }
  }

  socket.onerror = (error) => {
    console.error('WebSocket error:', error)
  }

  socket.onclose = () => {
    console.log('WebSocket disconnected')
  }

  return socket
}
