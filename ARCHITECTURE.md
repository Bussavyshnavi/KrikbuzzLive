
# Krikbuzz Live — System Architecture

## 1. Overview

Krikbuzz Live is a web-based cricket match centre. It uses a React and TypeScript frontend, a Python FastAPI backend, MongoDB Atlas for persistent storage, WebSockets for real-time delivery updates and the Groq API for AI-powered match features.

The application is divided into three main layers:

1. Presentation layer — React frontend.
2. Application layer — FastAPI backend and services.
3. Data and AI layer — MongoDB Atlas and Groq API.

## 2. Architecture Diagram

```mermaid
flowchart TD
    U[Fan / Browser]
    F[React + TypeScript Frontend]
    API[FastAPI Backend]
    AUTH[Authentication Routes]
    MATCH[Match Routes]
    PRED[Prediction Routes]
    AI[AI Commentary and Match Q&A]
    WS[WebSocket Manager]
    SIM[Match Simulator]
    DB[(MongoDB Atlas)]
    GROQ[Groq API]

    U --> F
    F -->|HTTP REST Requests| API
    F <-->|WebSocket Connection| WS

    API --> AUTH
    API --> MATCH
    API --> PRED
    API --> AI

    AUTH --> DB
    MATCH --> DB
    PRED --> DB
    AI --> GROQ
    AI --> DB

    SIM --> MATCH
    SIM --> DB
    SIM --> WS
    WS -->|Live Delivery Events| F
```

## 3. Frontend Architecture

The frontend is developed using React, TypeScript and Vite.

Responsibilities:

- Displays the cricket match centre and scoreboard.
- Shows the ball-by-ball delivery feed.
- Provides fan registration and login interfaces.
- Allows users to submit over-run predictions.
- Displays leaderboard information.
- Provides AI commentary and match question interfaces.

The frontend communicates with the backend through two channels:

- HTTP requests for API operations.
- WebSocket connection for real-time delivery events.

The backend URL is configured using the `VITE_API_URL` environment variable.

The authentication token is stored in browser local storage and used for authenticated operations.

## 4. Backend Architecture

The backend uses FastAPI and Uvicorn.

### Main responsibilities

- Exposes REST API endpoints.
- Handles fan registration and login.
- Hashes passwords and creates JWT authentication tokens.
- Retrieves match state and delivery information.
- Processes prediction submissions.
- Provides leaderboard information.
- Generates AI commentary and match question responses.
- Runs the demo match simulator.
- Broadcasts delivery events through WebSockets.

### Service components

**Match Engine**

- Reads deliveries from MongoDB.
- Calculates total runs, wickets, legal balls, overs and run rate.
- Saves new deliveries.
- Broadcasts saved delivery events to connected clients.

**Simulator**

- Generates demo cricket deliveries.
- Sends deliveries to the match engine.
- Stops the demo T20 innings after 20 overs or 10 wickets.

**WebSocket Manager**

- Maintains connected WebSocket clients.
- Broadcasts new delivery events to connected users.

**Authentication**

- Handles signup and login.
- Uses password hashing.
- Creates JWT tokens for authenticated users.

**AI Services**

- Connects AI features to the Groq API.
- Generates match commentary.
- Processes match-related questions.

## 5. Database Design

MongoDB Atlas is used as the persistent database.

The application uses the following collections:

### users

Stores fan account information and authentication data.

### balls

Stores ball-by-ball match delivery records.

Known delivery fields:

| Field | Description |
|---|---|
| `match_id` | Identifier of the match |
| `seq` | Delivery sequence number |
| `runs` | Runs recorded for the delivery |
| `is_wicket` | Whether a wicket occurred |
| `extra_type` | Extra type such as wide or no-ball |
| `created_at` | Delivery creation timestamp |

### predictions

Stores fan predictions and related scoring information.

### chat

Stores chat-related records used by the application.

## 6. Important API Routes

| Endpoint | Responsibility |
|---|---|
| `/api/health` | Backend health check |
| `/api/matches` | Match information |
| `/api/auth/signup` | Fan registration |
| `/api/auth/login` | Fan login |
| `/api/commentary` | AI match commentary |
| `/api/ask-match` | Match question answering |
| `/api/predictions` | Prediction functionality |
| `/api/leaderboard` | Leaderboard information |
| `/ws` | Real-time WebSocket connection |

The exact HTTP methods and request schemas are defined in the FastAPI application and its OpenAPI documentation.

## 7. Main Data Flows

### Match score flow

1. The frontend requests match information.
2. FastAPI calls the match engine.
3. The match engine reads stored deliveries from MongoDB.
4. It calculates runs, wickets, overs and run rate.
5. The backend returns the calculated match state to the frontend.

### Real-time delivery flow

1. The simulator generates a demo delivery.
2. The match engine saves the delivery in MongoDB.
3. The WebSocket manager broadcasts the delivery event.
4. Connected frontend clients receive the event.
5. The ball-by-ball feed updates.

### Authentication flow

1. A fan submits signup or login details.
2. FastAPI validates the request.
3. Passwords are hashed and verified using the authentication service.
4. On successful login, the backend creates a JWT.
5. The frontend stores the token and uses it for authenticated requests.

### AI interaction flow

1. The user requests commentary or submits a match-related question.
2. The frontend sends an HTTP request to FastAPI.
3. The backend processes the request using the AI integration.
4. The Groq API generates the response.
5. The backend returns the result to the frontend.

## 8. Design Decisions and Trade-offs

### MongoDB Atlas

A document database was selected to store users, deliveries, predictions and chat records. It provides a flexible structure for match-related records.

Trade-off: Relationships and consistency across collections need to be managed by application logic.

### WebSockets

WebSockets are used for live delivery updates instead of repeatedly polling the server for every new ball.

Trade-off: The application must handle connection errors, reconnections and disconnected clients.

### FastAPI

FastAPI provides asynchronous request handling, API validation and automatic OpenAPI documentation.

Trade-off: The application still depends on correct asynchronous database and connection management.

### Demo Match Simulator

A simulator provides repeatable cricket delivery events without depending on an external live cricket data provider.

Trade-off: Simulated deliveries are not official live match data.

### External AI API

The Groq API provides AI-generated commentary and match question responses without hosting a language model locally.

Trade-off: AI functionality depends on external API availability, credentials and usage limits.

### Separate Frontend and Backend Deployment

The frontend is hosted on Vercel and the backend on Render.

Trade-off: Cross-origin requests, environment variables, service availability and backend cold starts must be handled.

## 9. Deployment Architecture

- Frontend: Vercel
- Backend: Render
- Database: MongoDB Atlas
- AI provider: Groq API

Production environment variables are configured through the hosting platforms rather than committed to the repository.

## 10. Security Considerations

- Passwords are hashed before storage.
- JWT tokens are used for authenticated operations.
- Secrets and API keys are stored in environment variables.
- CORS is configured for the frontend origin.
- Database credentials are not included in source control.
