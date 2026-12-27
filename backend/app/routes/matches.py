
from fastapi import APIRouter, HTTPException, Query

from app.core.database import balls_collection
from app.services.match_engine import (
    DEMO_MATCH_ID,
    get_match_state
)

router = APIRouter(prefix="/api/matches", tags=["Matches"])


@router.get("")
async def get_matches():
    state = await get_match_state()

    return [
        {
            "id": DEMO_MATCH_ID,
            "name": "Krikbuzz Demo Match",
            "status": "live",
            "score": state
        }
    ]


@router.get("/{match_id}/balls")
async def get_balls(
    match_id: str,
    since: int = Query(default=0, ge=0)
):
    if match_id != DEMO_MATCH_ID:
        raise HTTPException(status_code=404, detail="Match not found")

    cursor = balls_collection.find(
        {"match_id": match_id, "seq": {"$gt": since}},
        {"_id": 0}
    ).sort("seq", 1)

    return await cursor.to_list(length=500)
