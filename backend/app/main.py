
import asyncio
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.database import (
    client,
    users_collection,
    balls_collection,
    predictions_collection,
)

from app.routes.auth import router as auth_router
from app.routes.matches import router as matches_router
from app.routes.websocket import router as websocket_router
from app.routes.predictions import router as predictions_router
from app.routes.leaderboard import router as leaderboard_router
from app.routes.chat import router as chat_router
from app.routes.commentary import router as commentary_router
from app.routes.ask_match import router as ask_match_router

from app.services.simulator import run_simulator


@asynccontextmanager
async def lifespan(app: FastAPI):

    await users_collection.create_index(
        "email",
        unique=True
    )

    await balls_collection.create_index(
        [("match_id", 1), ("seq", 1)],
        unique=True
    )

    await predictions_collection.create_index(
        [
            ("user_id", 1),
            ("match_id", 1),
            ("innings", 1),
            ("over", 1),
        ],
        unique=True
    )

    simulator_task = asyncio.create_task(
        run_simulator()
    )

    print("Krikbuzz simulator started!")

    yield

    simulator_task.cancel()

    try:
        await simulator_task
    except asyncio.CancelledError:
        print("Krikbuzz simulator stopped.")

    client.close()


app = FastAPI(
    title="Krikbuzz Live API",
    description="Real-time cricket match centre",
    version="1.0.0",
    lifespan=lifespan
)


frontend_origin = os.getenv("FRONTEND_ORIGIN", "").strip()

allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

if frontend_origin:
    allowed_origins.append(frontend_origin.rstrip("/"))


app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health_check():
    return {
        "status": "ok",
        "application": "Krikbuzz Live"
    }


app.include_router(auth_router)
app.include_router(matches_router)
app.include_router(websocket_router)
app.include_router(predictions_router)
app.include_router(leaderboard_router)
app.include_router(chat_router)
app.include_router(commentary_router)
app.include_router(ask_match_router)
