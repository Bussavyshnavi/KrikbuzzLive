# Krikbuzz Live — Architecture

## Overview
Krikbuzz Live uses a React frontend and FastAPI backend connected to MongoDB Atlas.

## Frontend
- Displays match score and ball-by-ball feed.
- Uses HTTP APIs for match data, commentary, authentication and predictions.
- Uses WebSockets for live delivery updates.
- Stores the authentication token in browser local storage.

## Backend
- FastAPI exposes REST endpoints.
- Authentication uses hashed passwords and JWT tokens.
- Match simulator generates demo deliveries.
- WebSocket manager broadcasts live updates.
- AI routes provide match commentary and question answering.
- Prediction and leaderboard routes manage fan scoring.

## Database
MongoDB Atlas stores users, deliveries, predictions and chat messages.

## Main API routes
- /api/health
- /api/matches
- /api/auth/signup
- /api/auth/login
- /api/commentary
- /api/ask-match
- /api/predictions
- /api/leaderboard
- /ws

## Data flow
React frontend -> FastAPI -> MongoDB Atlas
React frontend <- WebSocket <- FastAPI match engine
