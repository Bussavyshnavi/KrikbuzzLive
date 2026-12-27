# Krikbuzz Live

A real-time cricket match centre built with React, TypeScript, FastAPI, MongoDB Atlas and WebSockets.

## Features
- Live cricket scoreboard
- Ball-by-ball delivery updates
- AI-generated match commentary
- Ask Match AI
- Fan signup and login
- Next-over run predictions
- Fan leaderboard

## Technology
- Frontend: React, TypeScript, Vite, Tailwind CSS
- Backend: Python, FastAPI
- Database: MongoDB Atlas
- Real-time updates: WebSockets
- AI: Groq API

## Run locally

### Backend
`powershell
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
