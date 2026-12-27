
import asyncio

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from fastapi.encoders import jsonable_encoder

from app.core.database import balls_collection
from app.services.websocket_manager import manager


router = APIRouter(tags=["Live WebSocket"])


@router.websocket("/ws")
async def live_match(websocket: WebSocket):

    match_id = websocket.query_params.get("matchId", "demo")

    try:
        since = max(0, int(websocket.query_params.get("since", "0")))
    except ValueError:
        await websocket.close(code=1008)
        return

    if match_id != "demo":
        await websocket.close(code=1008)
        return

    await websocket.accept()

    # Register first so new deliveries are queued during replay.
    queue = await manager.connect(match_id)

    last_sent_seq = since

    try:
        cursor = balls_collection.find(
            {
                "match_id": match_id,
                "seq": {"$gt": since}
            },
            {"_id": 0}
        ).sort("seq", 1)

        # Replay all stored deliveries in sequence order.
        async for ball in cursor:
            await websocket.send_json(
                jsonable_encoder({
                    "type": "ball",
                    **ball
                })
            )

            last_sent_seq = ball["seq"]

        # Receive new deliveries and skip anything already replayed.
        while True:
            message = await queue.get()

            if message["seq"] <= last_sent_seq:
                continue

            await websocket.send_json(
                jsonable_encoder(message)
            )

            last_sent_seq = message["seq"]

    except WebSocketDisconnect:
        pass

    except asyncio.CancelledError:
        raise

    finally:
        manager.disconnect(match_id, queue)
