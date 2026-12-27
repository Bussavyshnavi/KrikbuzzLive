
import os

from fastapi import APIRouter, HTTPException
from groq import AsyncGroq

from app.core.database import balls_collection

router = APIRouter(
    prefix="/api/commentary",
    tags=["AI Commentary"]
)


@router.get("")
async def generate_commentary():

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="Groq API key is not configured"
        )

    cursor = balls_collection.find(
        {"match_id": "demo"}
    ).sort("seq", 1)

    total_runs = 0
    total_wickets = 0
    legal_balls = 0
    recent_balls = []

    async for ball in cursor:
        runs = int(ball.get("runs", 0))
        extra = ball.get("extra_type", "none")

        total_runs += runs

        if ball.get("is_wicket"):
            total_wickets += 1

        if extra not in ["wide", "no_ball"]:
            legal_balls += 1

        recent_balls.append({
            "seq": ball.get("seq"),
            "runs": runs,
            "wicket": bool(ball.get("is_wicket")),
            "extra": extra,
        })

    if not recent_balls:
        raise HTTPException(
            status_code=404,
            detail="No match data available"
        )

    recent_text = "\n".join(
        str(ball) for ball in recent_balls[-6:]
    )

    prompt = f"""
You are a professional live cricket commentator.

Write two or three exciting sentences about the latest
deliveries. Use only the supplied facts.

Current score: {total_runs}/{total_wickets}
Overs: {legal_balls // 6}.{legal_balls % 6}

Latest deliveries:
{recent_text}

Do not invent player names, team names, boundaries,
partnerships or match situations.
Return visible commentary text only.
"""

    try:
        groq_client = AsyncGroq(api_key=api_key)

        response = await groq_client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are Krikbuzz Live, a factual "
                        "and engaging cricket commentator. "
                        "Never invent match events."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            reasoning_effort="low",
            max_completion_tokens=1200,
            temperature=0.3,
        )

        message = response.choices[0].message
        commentary = message.content

        if isinstance(commentary, list):
            commentary = " ".join(
                part.get("text", "")
                for part in commentary
                if isinstance(part, dict)
            )

        if not commentary or not commentary.strip():
            raise HTTPException(
                status_code=502,
                detail="Groq returned empty commentary."
            )

        return {
            "match_id": "demo",
            "score": f"{total_runs}/{total_wickets}",
            "overs": f"{legal_balls // 6}.{legal_balls % 6}",
            "latest_sequence": recent_balls[-1]["seq"],
            "commentary": commentary.strip()
        }

    except HTTPException:
        raise

    except Exception as error:
        print("Commentary Groq error:", repr(error))

        raise HTTPException(
            status_code=502,
            detail="AI commentary generation failed. Check the backend terminal."
        )
