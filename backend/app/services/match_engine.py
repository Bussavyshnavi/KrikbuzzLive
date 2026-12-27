
from datetime import datetime, timezone

from app.core.database import balls_collection
from app.services.websocket_manager import manager


DEMO_MATCH_ID = "demo"


async def get_match_state():
    """Calculate the current score from stored deliveries."""

    cursor = balls_collection.find(
        {"match_id": DEMO_MATCH_ID}
    ).sort("seq", 1)

    balls = await cursor.to_list(length=None)

    total_runs = 0
    wickets = 0
    legal_balls = 0

    for ball in balls:
        total_runs += ball["runs"]

        if ball.get("is_wicket", False):
            wickets += 1

        if ball.get("extra_type") not in ["wide", "no_ball"]:
            legal_balls += 1

    overs = f"{legal_balls // 6}.{legal_balls % 6}"

    run_rate = (
        round(total_runs / (legal_balls / 6), 2)
        if legal_balls > 0 else 0.0
    )

    return {
        "match_id": DEMO_MATCH_ID,
        "runs": total_runs,
        "wickets": wickets,
        "overs": overs,
        "legal_balls": legal_balls,
        "run_rate": run_rate
    }


async def add_delivery(
    runs: int,
    is_wicket: bool = False,
    extra_type: str = "none"
):
    """Save a delivery and broadcast it to connected users."""

    last_ball = await balls_collection.find_one(
        {"match_id": DEMO_MATCH_ID},
        sort=[("seq", -1)]
    )

    seq = last_ball["seq"] + 1 if last_ball else 1

    delivery = {
        "match_id": DEMO_MATCH_ID,
        "seq": seq,
        "runs": runs,
        "is_wicket": is_wicket,
        "extra_type": extra_type,
        "created_at": datetime.now(timezone.utc)
    }

    await balls_collection.insert_one(delivery)

    # Broadcast only after MongoDB successfully saves the delivery.
    message = {
        "type": "ball",
        "seq": seq,
        "match_id": DEMO_MATCH_ID,
        "runs": runs,
        "is_wicket": is_wicket,
        "extra_type": extra_type
    }

    await manager.broadcast(DEMO_MATCH_ID, message)

    return delivery
