
import asyncio
import os

from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient

load_dotenv()

async def test_connection():
    mongo_url = os.getenv("MONGODB_URL")

    if not mongo_url:
        print("ERROR: MONGODB_URL not found in .env")
        return

    client = AsyncIOMotorClient(
        mongo_url,
        serverSelectionTimeoutMS=10000
    )

    try:
        await client.admin.command("ping")
        print("SUCCESS! MongoDB Atlas is connected.")
    except Exception as error:
        print("CONNECTION FAILED:")
        print(error)
    finally:
        client.close()

asyncio.run(test_connection())
