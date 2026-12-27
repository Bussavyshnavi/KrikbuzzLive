
import os

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from groq import AsyncGroq

from app.core.database import balls_collection

router = APIRouter(
    prefix="/api/ask-match",
    tags=["Ask Match AI"]
)


class MatchQuestion(BaseModel):
    question: str = Field(min_length=3, max_length=500)


@router.post("")
async def ask_match(data: MatchQuestion):

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="Groq API key is not configured"
        )

    cursor = balls_collection.find(
        {"match_id": "demo"}
    ).sort("seq", 1)

    runs = 0
    wickets = 0
    legal_balls = 0
    recent_balls = []

    async for ball in cursor:
        runs += int(ball.get("runs", 0))

        if ball.get("is_wicket"):
            wickets += 1

        if ball.get("extra_type") not in ["wide", "no_ball"]:
            legal_balls += 1

        recent_balls.append({
            "seq": ball.get("seq"),
            "runs": ball.get("runs", 0),
            "wicket": bool(ball.get("is_wicket")),
            "extra": ball.get("extra_type", "none"),
        })

    if not recent_balls:
        raise HTTPException(
            status_code=404,
            detail="No match data available"
        )

    recent_text = "\n".join(
        str(ball) for ball in recent_balls[-12:]
    )

    match_context = f"""
Live match data:
Score: {runs}/{wickets}
Overs: {legal_balls // 6}.{legal_balls % 6}

Recent deliveries:
{recent_text}
"""

    try:
        groq_client = AsyncGroq(api_key=api_key)

        response = await groq_client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are Krikbuzz Match Assistant. "
                        "Answer using only supplied match facts. "
                        "Never invent players, teams or statistics. "
                        "If information is unavailable, say so. "
                        "Always provide a short visible text answer."
                    )
                },
                {
                    "role": "user",
                    "content": (
                        match_context
                        + "\nFan question: "
                        + data.question
                    )
                }
            ],
            reasoning_effort="low",
            max_completion_tokens=1200,
            temperature=0.3,
        )

        message = response.choices[0].message
        answer = message.content

        if isinstance(answer, list):
            answer = " ".join(
                part.get("text", "")
                for part in answer
                if isinstance(part, dict)
            )

        if not answer or not answer.strip():
            raise HTTPException(
                status_code=502,
                detail="Groq returned no visible answer. Please retry."
            )

        return {
            "question": data.question,
            "answer": answer.strip(),
            "match_score": f"{runs}/{wickets}",
            "overs": f"{legal_balls // 6}.{legal_balls % 6}",
        }

    except HTTPException:
        raise

    except Exception as error:
        print("Ask Match Groq error:", repr(error))

        raise HTTPException(
            status_code=502,
            detail="AI request failed. Check the backend terminal."
        )
