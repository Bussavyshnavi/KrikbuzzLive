
from fastapi import APIRouter
from bson import ObjectId

from app.core.database import (
    balls_collection,
    predictions_collection,
    users_collection,
)

router = APIRouter(
    prefix="/api/leaderboard",
    tags=["Leaderboard"]
)


def get_bucket(runs: int) -> str:
    if runs <= 5:
        return "0-5"
    elif runs <= 10:
        return "6-10"
    return "11+"


def calculate_points(predicted: str, actual: str) -> int:
    buckets = ["0-5", "6-10", "11+"]

    if predicted not in buckets or actual not in buckets:
        return 0

    difference = abs(
        buckets.index(predicted) - buckets.index(actual)
    )

    if difference == 0:
        return 10
    elif difference == 1:
        return 3

    return 0


async def update_prediction_scores():
    cursor = balls_collection.find(
        {"match_id": "demo"}
    ).sort("seq", 1)

    legal_balls = 0
    over_runs = 0
    completed_overs = {}

    async for ball in cursor:
        over_number = legal_balls // 6 + 1

        over_runs += int(ball.get("runs", 0))

        if ball.get("extra_type") not in ["wide", "no_ball"]:
            legal_balls += 1

            if legal_balls % 6 == 0:
                completed_overs[over_number] = over_runs
                over_runs = 0

    predictions = predictions_collection.find({
        "match_id": "demo",
        "innings": 1,
        "scored": False,
    })

    async for prediction in predictions:
        over_number = prediction["over"]

        if over_number not in completed_overs:
            continue

        actual_bucket = get_bucket(
            completed_overs[over_number]
        )

        points = calculate_points(
            prediction["bucket"],
            actual_bucket
        )

        await predictions_collection.update_one(
            {
                "_id": prediction["_id"],
                "scored": False,
            },
            {
                "$set": {
                    "scored": True,
                    "actual_bucket": actual_bucket,
                    "points": points,
                }
            }
        )


@router.get("")
async def get_leaderboard():
    await update_prediction_scores()

    pipeline = [
        {
            "$match": {
                "match_id": "demo",
                "scored": True,
            }
        },
        {
            "$group": {
                "_id": "$user_id",
                "total_points": {"$sum": "$points"},
                "predictions_count": {"$sum": 1},
            }
        },
        {
            "$sort": {
                "total_points": -1,
                "predictions_count": -1,
            }
        },
        {"$limit": 100},
    ]

    results = await predictions_collection.aggregate(
        pipeline
    ).to_list(length=100)

    leaderboard = []

    for rank, result in enumerate(results, start=1):
        user = None

        if ObjectId.is_valid(result["_id"]):
            user = await users_collection.find_one(
                {"_id": ObjectId(result["_id"])}
            )

        leaderboard.append({
            "rank": rank,
            "user": (
                user.get("name") or user.get("email", "Fan")
                if user else "Fan"
            ),
            "total_points": result["total_points"],
            "predictions_count": result["predictions_count"],
        })

    return leaderboard
