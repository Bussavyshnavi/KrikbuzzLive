
# Krikbuzz Live 🏏

A real-time cricket match centre built using React, TypeScript, FastAPI, MongoDB Atlas and WebSockets.

## Live Project

- **Frontend:** https://krikbuzz-live-ochre-chi.vercel.app/
- **GitHub Repository:** https://github.com/Bussavyshnavi/KrikbuzzLive
- **Backend API:** https://krikbuzz-live-api-7973.onrender.com/docs?utm_source=chatgpt.com


## Features

- Live match scoreboard with runs, wickets, overs and run rate.
- Ball-by-ball delivery feed with real-time WebSocket updates.
- AI-generated match commentary.
- Ask Match AI for match-related questions.
- Fan registration and login using password hashing and JWT authentication.
- Next-over run predictions.
- Fan leaderboard with prediction points.
- Backend match simulator for demo match data.

> **Demo data note:** The current match uses a backend simulator that generates demo deliveries. It is not connected to an official live cricket data provider.

## Technology Stack

### Frontend
- React
- TypeScript
- Vite
- Tailwind CSS

### Backend
- Python
- FastAPI
- Uvicorn
- Motor (asynchronous MongoDB driver)
- WebSockets

### Database
- MongoDB Atlas

### AI
- Groq API

### Deployment
- Frontend: Vercel
- Backend: Render
- Database: MongoDB Atlas

## Project Structure

```text
KrikbuzzLive/
├── backend/
│   ├── app/
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   └── database.py
│   │   ├── routes/
│   │   ├── services/
│   │   │   ├── match_engine.py
│   │   │   ├── simulator.py
│   │   │   └── websocket_manager.py
│   │   └── main.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   └── services/
│   │       ├── api.ts
│   │       └── websocket.ts
│   ├── package.json
│   └── .env.example
├── ARCHITECTURE.md
└── README.md
```

## Local Setup

### Prerequisites

- Python 3.11+
- Node.js 20+
- npm
- MongoDB Atlas account
- Groq API key for AI features

### 1. Clone the repository

```powershell
git clone https://github.com/Bussavyshnavi/KrikbuzzLive.git
cd KrikbuzzLive
```

### 2. Configure the backend

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create a `.env` file inside the `backend` directory using `.env.example` as a template.

Configure your own MongoDB connection string, database name, secret key and Groq API key.

Start the backend:

```powershell
uvicorn app.main:app --reload
```

Backend runs locally at:

http://127.0.0.1:8000

Interactive API documentation:

http://127.0.0.1:8000/docs

### 3. Configure the frontend

Open a second terminal:

```powershell
cd frontend
npm install
```

Create a `.env.local` file inside `frontend` using the frontend `.env.example` template.

Set the backend URL:

```env
VITE_API_URL=http://127.0.0.1:8000
```

Start the frontend:

```powershell
npm run dev
```

Frontend runs locally at:

http://localhost:5173

## Environment Variables

Never commit real credentials or secret values.

### Backend (`backend/.env`)

See `backend/.env.example` for the required variable names:

- `MONGODB_URL` – MongoDB Atlas connection string.
- `DATABASE_NAME` – MongoDB database name.
- `SECRET_KEY` – Secret used for JWT signing.
- `GROQ_API_KEY` – API key used by AI features.
- `FRONTEND_ORIGIN` – Frontend origin allowed by production CORS.

### Frontend (`frontend/.env.local`)

- `VITE_API_URL` – Base URL of the backend API.

Example:

```env
VITE_API_URL=http://127.0.0.1:8000
```

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Backend health check |
| GET | `/api/matches` | Match information |
| POST | `/api/auth/signup` | Fan registration |
| POST | `/api/auth/login` | Fan login |
| GET | `/api/commentary` | Generate AI commentary |
| POST | `/api/ask-match` | Ask Match AI |
| `/` | `/api/predictions` | Prediction functionality |
| `/` | `/api/leaderboard` | Leaderboard |
| WS | `/ws` | Live delivery updates |

For request details, use the interactive API documentation at `/docs`.

## Database Collections

MongoDB Atlas stores application data in these collections:

- `users` – Fan account information and authentication data.
- `balls` – Match deliveries, including match ID, sequence, runs, wicket status, extras and creation time.
- `predictions` – Fan over predictions and their scoring information.
- `chat` – Match-related chat or AI interaction records.

## Testing and Feature Status

The following features have been manually tested on the deployed application:

- [x] Frontend deployment
- [x] Backend deployment and health endpoint
- [x] MongoDB connection
- [x] Match scoreboard
- [x] WebSocket ball-by-ball updates
- [x] AI match commentary
- [x] Ask Match AI
- [x] Fan signup and login
- [x] Prediction submission
- [x] Leaderboard

These are manual verification results; they should not be interpreted as a claim that automated test coverage exists for every feature.

## AI Usage Log

AI assistance was used during development for debugging, understanding implementation issues, code guidance, documentation refinement and deployment troubleshooting.

The project code was integrated and tested by the developer. AI-generated suggestions were reviewed and adapted to the application.

## Security Notes

- Do not commit `.env`, `.env.local`, API keys, database credentials or JWT secrets.
- Use strong secrets in production.
- Passwords are stored using password hashing rather than plaintext.
- Configure CORS to allow only the intended frontend origin in production.
- Use test accounts for demonstrations. Do not publish real user credentials.

## Author

**Krikbuzz Live**  
GitHub: https://github.com/Bussavyshnavi/KrikbuzzLive
