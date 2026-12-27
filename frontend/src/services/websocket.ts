
export function connectToLiveMatch(
  onBall: (ball: any) => void
) {
  const socket = new WebSocket(
    'ws://127.0.0.1:8000/ws?matchId=demo&since=0'
  )

  socket.onopen = () => {
    console.log('Connected to Krikbuzz Live WebSocket!')
  }

  socket.onmessage = (event) => {
    const ball = JSON.parse(event.data)
    onBall(ball)
  }

  socket.onerror = (error) => {
    console.error('WebSocket error:', error)
  }

  socket.onclose = () => {
    console.log('WebSocket disconnected')
  }

  return socket
}
