
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.core.database import chat_collection
from app.core.dependencies import get_current_fan

router = APIRouter(
    prefix="/api/chat",
    tags=["Live Chat"]
)


class ChatMessage(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=500
    )


def moderate_message(message: str):
    text = message.strip()

    if not text:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )

    # Basic rule-based moderation.
    blocked_phrases = [
        "kill yourself",
        "go die",
        "racial slur"
    ]

    lowered = text.lower()

    if any(phrase in lowered for phrase in blocked_phrases):
        raise HTTPException(
            status_code=400,
            detail="Message rejected by chat moderation"
        )

    return text


@router.post("")
async def send_message(
    data: ChatMessage,
    user: dict = Depends(get_current_fan)
):
    now = datetime.now(timezone.utc)
    user_id = str(user["_id"])

    # Allow a maximum of 5 messages in 10 seconds.
    window_start = now - timedelta(seconds=10)

    recent_count = await chat_collection.count_documents({
        "user_id": user_id,
        "created_at": {"$gte": window_start}
    })

    if recent_count >= 5:
        raise HTTPException(
            status_code=429,
            detail="Too many messages. Please wait before sending again."
        )

    clean_message = moderate_message(data.message)

    message_document = {
        "user_id": user_id,
        "username": user.get("name") or user.get("email", "Fan"),
        "match_id": "demo",
        "message": clean_message,
        "created_at": now
    }

    result = await chat_collection.insert_one(
        message_document
    )

    return {
        "message": "Message sent successfully",
        "id": str(result.inserted_id),
        "username": message_document["username"],
        "text": clean_message,
        "created_at": now.isoformat()
    }


@router.get("")
async def get_messages(
    user: dict = Depends(get_current_fan)
):
    cursor = chat_collection.find(
        {"match_id": "demo"}
    ).sort("created_at", -1).limit(50)

    messages = await cursor.to_list(length=50)

    return [
        {
            "id": str(item["_id"]),
            "username": item.get("username", "Fan"),
            "message": item.get("message", ""),
            "created_at": item["created_at"].isoformat()
        }
        for item in reversed(messages)
    ]
