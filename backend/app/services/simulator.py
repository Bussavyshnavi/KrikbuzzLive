
import asyncio
import random

from app.services.match_engine import add_delivery


async def run_simulator():
    """Generate demo cricket deliveries continuously."""

    outcomes = [
        (0, False, "none"),
        (1, False, "none"),
        (2, False, "none"),
        (3, False, "none"),
        (4, False, "none"),
        (6, False, "none"),
        (0, True, "none"),
        (1, False, "wide"),
        (1, False, "no_ball"),
    ]

    while True:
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
