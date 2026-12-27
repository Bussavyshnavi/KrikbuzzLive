
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from datetime import datetime, timezone

from app.core.database import (
    predictions_collection,
    balls_collection
)
from app.core.dependencies import get_current_fan

router = APIRouter(
    prefix="/api/predictions",
    tags=["Predictions"]
)


class PredictionRequest(BaseModel):
    innings: int = Field(default=1, ge=1)
    over: int = Field(ge=1)
    bucket: str


@router.post("")
async def submit_prediction(
    data: PredictionRequest,
    user: dict = Depends(get_current_fan)
):
    if data.bucket not in ["0-5", "6-10", "11+"]:
        raise HTTPException(
            status_code=400,
            detail="Bucket must be 0-5, 6-10 or 11+"
        )

    # Calculate the current over from stored legal deliveries.
    cursor = balls_collection.find(
        {"match_id": "demo"}
    ).sort("seq", 1)

    legal_balls = 0

    async for ball in cursor:
        if ball.get("extra_type") not in ["wide", "no_ball"]:
            legal_balls += 1

    current_over = legal_balls // 6 + 1

    # Predictions must be for an over that has not started.
    if data.over <= current_over:
        raise HTTPException(
            status_code=400,
            detail="Predictions are locked for this over"
        )

    prediction = {
        "user_id": str(user["_id"]),
        "match_id": "demo",
        "innings": data.innings,
        "over": data.over,
        "bucket": data.bucket,
        "points": 0,
        "scored": False,
        "created_at": datetime.now(timezone.utc)
    }

    existing = await predictions_collection.find_one({
        "user_id": prediction["user_id"],
        "match_id": "demo",
        "innings": data.innings,
        "over": data.over
    })

    if existing:
        raise HTTPException(
            status_code=409,
            detail="You have already predicted this over"
        )

    await predictions_collection.insert_one(prediction)

    return {
        "message": "Prediction submitted successfully",
        "over": data.over,
        "bucket": data.bucket
    }


@router.get("/mine")
async def get_my_predictions(
    user: dict = Depends(get_current_fan)
):
    cursor = predictions_collection.find(
        {"user_id": str(user["_id"]), "match_id": "demo"},
        {"_id": 0}
    ).sort("over", 1)

    predictions = await cursor.to_list(length=100)

    return predictions
