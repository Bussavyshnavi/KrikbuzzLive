
import { useEffect, useState, type FormEvent } from 'react'
import {
  getMatches,
  getCommentary,
  askMatchAI,
  getLeaderboard,
  signup,
  login,
  submitPrediction,
  getMyPredictions,
} from './services/api'
import { connectToLiveMatch } from './services/websocket'

interface Match {
  id: string
  name: string
  status: string
  score: {
    runs: number
    wickets: number
    overs: string
    run_rate: number
  }
}

interface Ball {
  seq: number
  runs: number
  is_wicket: boolean
  extra_type: string
}

interface Commentary {
  score: string
  overs: string
  commentary: string
}

interface LeaderboardItem {
  rank: number
  user: string
  total_points: number
  predictions_count: number
}

interface User {
  id: string
  name: string
  email: string
  role: string
}

interface Prediction {
  innings: number
  over: number
  bucket: string
  points: number
  scored: boolean
  actual_bucket?: string
}

function App() {
  const [match, setMatch] = useState<Match | null>(null)
  const [balls, setBalls] = useState<Ball[]>([])
  const [error, setError] = useState('')

  const [commentary, setCommentary] = useState<Commentary | null>(null)
  const [commentaryLoading, setCommentaryLoading] = useState(false)
  const [commentaryError, setCommentaryError] = useState('')

  const [question, setQuestion] = useState('')
  const [answer, setAnswer] = useState('')
  const [askLoading, setAskLoading] = useState(false)
  const [askError, setAskError] = useState('')

  const [leaderboard, setLeaderboard] = useState<LeaderboardItem[]>([])
  const [leaderboardLoading, setLeaderboardLoading] = useState(false)
  const [leaderboardError, setLeaderboardError] = useState('')

  const [user, setUser] = useState<User | null>(() => {
    try {
      const saved = localStorage.getItem('user')
      return saved ? JSON.parse(saved) : null
    } catch {
      return null
    }
  })

  const [authMode, setAuthMode] = useState<'login' | 'signup'>('login')
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [authLoading, setAuthLoading] = useState(false)
  const [authError, setAuthError] = useState('')
  const [authMessage, setAuthMessage] = useState('')

  const [predictionOver, setPredictionOver] = useState(2)
  const [predictionBucket, setPredictionBucket] = useState('0-5')
  const [predictions, setPredictions] = useState<Prediction[]>([])
  const [predictionLoading, setPredictionLoading] = useState(false)
  const [predictionError, setPredictionError] = useState('')
  const [predictionMessage, setPredictionMessage] = useState('')

  useEffect(() => {
    const loadMatch = async () => {
      try {
        const matches = await getMatches()
        setMatch(matches[0])
        setError('')
      } catch {
        setError('Unable to connect to the match server.')
      }
    }

    loadMatch()
    const interval = setInterval(loadMatch, 3000)

    return () => clearInterval(interval)
  }, [])

  useEffect(() => {
    const socket = connectToLiveMatch((ball: Ball) => {
      if (ball.seq !== undefined) {
        setBalls((previous) => {
          if (previous.some((item) => item.seq === ball.seq)) {
            return previous
          }

          return [...previous, ball].slice(-10)
        })
      }
    })

    return () => socket.close()
  }, [])

  const currentOver = match
    ? Math.floor(Number(match.score.overs.split('.')[0])) + 1
    : 1

  useEffect(() => {
    setPredictionOver(currentOver + 1)
  }, [currentOver])

  const loadCommentary = async () => {
    setCommentaryLoading(true)
    setCommentaryError('')

    try {
      const data = await getCommentary()
      setCommentary(data)
    } catch {
      setCommentaryError('Unable to generate commentary. Please try again.')
    } finally {
      setCommentaryLoading(false)
    }
  }

  const handleAskAI = async (event: FormEvent) => {
    event.preventDefault()

    if (question.trim().length < 3) {
      setAskError('Please enter a question with at least 3 characters.')
      return
    }

    setAskLoading(true)
    setAskError('')
    setAnswer('')

    try {
      const data = await askMatchAI(question.trim())
      setAnswer(data.answer)
    } catch {
      setAskError('Unable to get an AI answer. Please try again.')
    } finally {
      setAskLoading(false)
    }
  }

  const loadLeaderboard = async () => {
    setLeaderboardLoading(true)
    setLeaderboardError('')

    try {
      const data = await getLeaderboard()
      setLeaderboard(data)
    } catch {
      setLeaderboardError('Unable to load leaderboard.')
    } finally {
      setLeaderboardLoading(false)
    }
  }

  const loadMyPredictions = async () => {
    try {
      const data = await getMyPredictions()
      setPredictions(data)
    } catch (err) {
      setPredictionError(
        err instanceof Error ? err.message : 'Unable to load predictions.'
      )
    }
  }

  useEffect(() => {
    loadLeaderboard()
  }, [])

  useEffect(() => {
    if (user) {
      loadMyPredictions()
    } else {
      setPredictions([])
    }
  }, [user])

  const handleAuth = async (event: FormEvent) => {
    event.preventDefault()
    setAuthLoading(true)
    setAuthError('')
    setAuthMessage('')

    try {
      const data =
        authMode === 'signup'
          ? await signup(name.trim(), email.trim(), password)
          : await login(email.trim(), password)

      setUser(data.user)
      setPassword('')
      setAuthMessage(
        authMode === 'signup'
          ? 'Account created successfully!'
          : 'Login successful!'
      )
    } catch (err) {
      setAuthError(
        err instanceof Error ? err.message : 'Authentication failed.'
      )
    } finally {
      setAuthLoading(false)
    }
  }

  const handleLogout = () => {
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    setUser(null)
    setAuthMessage('')
    setPredictionMessage('')
    setPredictionError('')
  }

  const handlePrediction = async (event: FormEvent) => {
    event.preventDefault()

    setPredictionLoading(true)
    setPredictionError('')
    setPredictionMessage('')

    try {
      if (predictionOver <= currentOver) {
        throw new Error('Choose an over that has not started yet.')
      }

      const data = await submitPrediction(
        1,
        predictionOver,
        predictionBucket
      )

      setPredictionMessage(data.message)
      await loadMyPredictions()
      await loadLeaderboard()
    } catch (err) {
      setPredictionError(
        err instanceof Error ? err.message : 'Prediction failed.'
      )
    } finally {
      setPredictionLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-[#080d18] text-white">
      <nav className="flex items-center justify-between border-b border-gray-800 px-6 py-5">
        <h1 className="text-2xl font-bold text-green-400">
          KRIKBUZZ LIVE
        </h1>
        <span className="text-sm text-green-400">● LIVE</span>
      </nav>

      <main className="mx-auto max-w-5xl space-y-6 p-6">
        <section>
          <p className="text-sm text-gray-400">
            REAL-TIME CRICKET CENTRE
          </p>
          <h2 className="mt-2 text-3xl font-bold">Match Centre</h2>
        </section>

        {error && (
          <p className="rounded-lg bg-red-900/30 p-4 text-red-300">
            {error}
          </p>
        )}

        {match && (
          <section className="rounded-2xl border border-gray-700 bg-[#111a2b] p-6">
            <div className="flex justify-between">
              <span className="text-gray-400">{match.name}</span>
              <span className="text-green-400">● LIVE NOW</span>
            </div>

            <div className="mt-8">
              <p className="text-5xl font-bold">
                {match.score.runs}/{match.score.wickets}
              </p>
              <p className="mt-3 text-gray-400">
                Overs: {match.score.overs}
              </p>
            </div>

            <div className="mt-8 grid grid-cols-2 border-t border-gray-700 pt-5">
              <div>
                <p className="text-sm text-gray-400">Run Rate</p>
                <p className="mt-2 text-2xl font-semibold">
                  {match.score.run_rate.toFixed(2)}
                </p>
              </div>

              <div>
                <p className="text-sm text-gray-400">Status</p>
                <p className="mt-2 text-lg text-green-400">
                  {match.status}
                </p>
              </div>
            </div>
          </section>
        )}

        {/* Live Ball Feed */}
        <section className="rounded-2xl border border-gray-700 bg-[#111a2b] p-6">
          <div className="flex items-center justify-between">
            <h2 className="text-xl font-bold">Ball-by-Ball Feed</h2>
            <span className="text-sm text-green-400">● LIVE</span>
          </div>

          <div className="mt-5 space-y-3">
            {balls.length === 0 && (
              <p className="text-gray-400">
                Waiting for live deliveries...
              </p>
            )}

            {[...balls].reverse().map((ball) => (
              <div
                key={ball.seq}
                className="flex items-center justify-between rounded-lg bg-[#080d18] p-4"
              >
                <span className="text-gray-400">
                  Delivery #{ball.seq}
                </span>
                <span className="font-semibold text-green-400">
                  {ball.is_wicket
                    ? 'WICKET!'
                    : ball.extra_type !== 'none'
                      ? ball.extra_type.toUpperCase()
                      : `${ball.runs} RUNS`}
                </span>
              </div>
            ))}
          </div>
        </section>

        {/* AI Commentary */}
        <section className="rounded-2xl border border-gray-700 bg-[#111a2b] p-6">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <h2 className="text-xl font-bold text-green-400">
              AI Match Commentary
            </h2>

            <button
              onClick={loadCommentary}
              disabled={commentaryLoading}
              className="rounded-lg bg-green-500 px-5 py-2 font-semibold text-black hover:bg-green-400 disabled:opacity-50"
            >
              {commentaryLoading ? 'Generating...' : 'Generate Commentary'}
            </button>
          </div>

          {commentaryError && (
            <p className="mt-4 text-red-400">{commentaryError}</p>
          )}

          {commentary && (
            <div className="mt-5 rounded-lg bg-[#080d18] p-5">
              <p className="text-sm text-gray-400">
                Score: {commentary.score} | Overs: {commentary.overs}
              </p>
              <p className="mt-3 leading-7 text-gray-200">
                {commentary.commentary}
              </p>
            </div>
          )}
        </section>

        {/* Ask Match AI */}
        <section className="rounded-2xl border border-gray-700 bg-[#111a2b] p-6">
          <h2 className="text-xl font-bold text-green-400">
            Ask Match AI
          </h2>

          <p className="mt-2 text-sm text-gray-400">
            Ask questions about the current match.
          </p>

          <form onSubmit={handleAskAI} className="mt-5 space-y-4">
            <input
              type="text"
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder="What is the current score?"
              maxLength={500}
              className="w-full rounded-lg border border-gray-700 bg-[#080d18] p-4 text-white outline-none focus:border-green-400"
            />

            <button
              type="submit"
              disabled={askLoading}
              className="rounded-lg bg-green-500 px-6 py-3 font-semibold text-black disabled:opacity-50"
            >
              {askLoading ? 'Thinking...' : 'Ask AI'}
            </button>
          </form>

          {askError && (
            <p className="mt-4 text-red-400">{askError}</p>
          )}

          {answer && (
            <div className="mt-5 rounded-lg bg-[#080d18] p-5">
              <p className="font-semibold text-green-400">AI Answer</p>
              <p className="mt-3 leading-7 text-gray-200">{answer}</p>
            </div>
          )}
        </section>

        {/* Authentication */}
        <section className="rounded-2xl border border-gray-700 bg-[#111a2b] p-6">
          {user ? (
            <div>
              <h2 className="text-xl font-bold text-green-400">
                Welcome, {user.name}!
              </h2>
              <p className="mt-2 text-gray-400">{user.email}</p>
              <button
                onClick={handleLogout}
                className="mt-4 rounded-lg border border-red-500 px-5 py-2 text-red-400"
              >
                Logout
              </button>
            </div>
          ) : (
            <>
              <h2 className="text-xl font-bold text-green-400">
                Fan Account
              </h2>

              <div className="mt-4 flex gap-3">
                <button
                  onClick={() => {
                    setAuthMode('login')
                    setAuthError('')
                  }}
                  className={`rounded-lg px-5 py-2 ${authMode === 'login' ? 'bg-green-500 text-black' : 'bg-[#080d18]'}`}
                >
                  Login
                </button>

                <button
                  onClick={() => {
                    setAuthMode('signup')
                    setAuthError('')
                  }}
                  className={`rounded-lg px-5 py-2 ${authMode === 'signup' ? 'bg-green-500 text-black' : 'bg-[#080d18]'}`}
                >
                  Sign Up
                </button>
              </div>

              <form onSubmit={handleAuth} className="mt-5 space-y-4">
                {authMode === 'signup' && (
                  <input
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    placeholder="Your name"
                    required
                    minLength={2}
                    maxLength={50}
                    className="w-full rounded-lg border border-gray-700 bg-[#080d18] p-4 text-white"
                  />
                )}

                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="Email address"
                  required
                  className="w-full rounded-lg border border-gray-700 bg-[#080d18] p-4 text-white"
                />

                <input
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Password (minimum 8 characters)"
                  required
                  minLength={8}
                  maxLength={72}
                  className="w-full rounded-lg border border-gray-700 bg-[#080d18] p-4 text-white"
                />

                <button
                  type="submit"
                  disabled={authLoading}
                  className="rounded-lg bg-green-500 px-6 py-3 font-semibold text-black disabled:opacity-50"
                >
                  {authLoading
                    ? 'Please wait...'
                    : authMode === 'signup'
                      ? 'Create Account'
                      : 'Login'}
                </button>
              </form>

              {authError && (
                <p className="mt-4 text-red-400">{authError}</p>
              )}

              {authMessage && (
                <p className="mt-4 text-green-400">{authMessage}</p>
              )}
            </>
          )}
        </section>

        {/* Predictions */}
        <section className="rounded-2xl border border-gray-700 bg-[#111a2b] p-6">
          <h2 className="text-xl font-bold text-green-400">
            Predict the Next Over
          </h2>

          <p className="mt-2 text-sm text-gray-400">
            Predict the total runs in a future over and earn points.
          </p>

          {!user ? (
            <p className="mt-5 text-yellow-400">
              Please log in or create a fan account to submit predictions.
            </p>
          ) : (
            <>
              <form onSubmit={handlePrediction} className="mt-5 space-y-4">
                <div>
                  <label className="mb-2 block text-sm text-gray-400">
                    Over number
                  </label>
                  <input
                    type="number"
                    min={currentOver + 1}
                    value={predictionOver}
                    onChange={(e) =>
                      setPredictionOver(Number(e.target.value))
                    }
                    required
                    className="w-full rounded-lg border border-gray-700 bg-[#080d18] p-4 text-white"
                  />
                </div>

                <div>
                  <label className="mb-2 block text-sm text-gray-400">
                    Predicted runs
                  </label>
                  <select
                    value={predictionBucket}
                    onChange={(e) => setPredictionBucket(e.target.value)}
                    className="w-full rounded-lg border border-gray-700 bg-[#080d18] p-4 text-white"
                  >
                    <option value="0-5">0–5 runs</option>
                    <option value="6-10">6–10 runs</option>
                    <option value="11+">11+ runs</option>
                  </select>
                </div>

                <button
                  type="submit"
                  disabled={predictionLoading}
                  className="rounded-lg bg-green-500 px-6 py-3 font-semibold text-black disabled:opacity-50"
                >
                  {predictionLoading ? 'Submitting...' : 'Submit Prediction'}
                </button>
              </form>

              {predictionMessage && (
                <p className="mt-4 text-green-400">
                  {predictionMessage}
                </p>
              )}

              {predictionError && (
                <p className="mt-4 text-red-400">
                  {predictionError}
                </p>
              )}

              <div className="mt-6 border-t border-gray-700 pt-5">
                <h3 className="font-semibold">My Predictions</h3>

                {predictions.length === 0 ? (
                  <p className="mt-3 text-gray-400">
                    You haven't submitted any predictions yet.
                  </p>
                ) : (
                  <div className="mt-4 space-y-3">
                    {predictions.map((item, index) => (
                      <div
                        key={`${item.innings}-${item.over}-${index}`}
                        className="flex items-center justify-between rounded-lg bg-[#080d18] p-4"
                      >
                        <div>
                          <p className="font-semibold">
                            Over {item.over}
                          </p>
                          <p className="text-sm text-gray-400">
                            Predicted: {item.bucket} runs
                          </p>
                          {item.scored && (
                            <p className="text-sm text-gray-400">
                              Actual: {item.actual_bucket}
                            </p>
                          )}
                        </div>

                        <p className="font-bold text-green-400">
                          {item.scored
                            ? `${item.points} pts`
                            : 'Pending'}
                        </p>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </>
          )}
        </section>

        {/* Fan Leaderboard */}
        <section className="rounded-2xl border border-gray-700 bg-[#111a2b] p-6">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <h2 className="text-xl font-bold text-green-400">
              Fan Leaderboard
            </h2>

            <button
              onClick={loadLeaderboard}
              disabled={leaderboardLoading}
              className="rounded-lg bg-green-500 px-5 py-2 font-semibold text-black disabled:opacity-50"
            >
              {leaderboardLoading ? 'Loading...' : 'Refresh Leaderboard'}
            </button>
          </div>

          {leaderboardError && (
            <p className="mt-4 text-red-400">{leaderboardError}</p>
          )}

          {!leaderboardLoading &&
            leaderboard.length === 0 &&
            !leaderboardError && (
              <p className="mt-5 text-gray-400">
                No scored predictions yet.
              </p>
            )}

          <div className="mt-5 space-y-3">
            {leaderboard.map((item) => (
              <div
                key={item.rank}
                className="flex items-center justify-between rounded-lg bg-[#080d18] p-4"
              >
                <div>
                  <p className="font-semibold">
                    #{item.rank} {item.user}
                  </p>
                  <p className="text-sm text-gray-400">
                    {item.predictions_count} predictions
                  </p>
                </div>

                <p className="font-bold text-green-400">
                  {item.total_points} pts
                </p>
              </div>
            ))}
          </div>
        </section>
      </main>
    </div>
  )
}

export default App
