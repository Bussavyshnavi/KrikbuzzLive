
import asyncio
import random

from app.services.match_engine import add_delivery, get_match_state


async def run_simulator():
    """Generate realistic demo deliveries for one T20 innings."""

    outcomes = [
        (0, False, "none"),
        (0, False, "none"),
        (0, False, "none"),
        (0, False, "none"),
        (0, False, "none"),
        (1, False, "none"),
        (1, False, "none"),
        (1, False, "none"),
        (1, False, "none"),
        (1, False, "none"),
        (2, False, "none"),
        (2, False, "none"),
        (3, False, "none"),
        (4, False, "none"),
        (4, False, "none"),
        (4, False, "none"),
        (6, False, "none"),
        (0, True, "none"),
        (0, True, "none"),
        (1, False, "wide"),
        (1, False, "no_ball"),
    ]

    while True:
        state = await get_match_state()

        # End the T20 innings after 20 overs or 10 wickets.
        if state["legal_balls"] >= 120 or state["wickets"] >= 10:
            print("T20 innings completed. Simulator stopped.")
            break

        runs, is_wicket, extra_type = random.choice(outcomes)

        try:
            delivery = await add_delivery(
                runs=runs,
                is_wicket=is_wicket,
                extra_type=extra_type
            )

            print(
                f"Ball #{delivery['seq']} | "
                f"Runs: {runs} | "
                f"Wicket: {is_wicket} | "
                f"Extra: {extra_type}"
            )

        except Exception as error:
            print(f"Simulator error: {error}")

        await asyncio.sleep(3)
