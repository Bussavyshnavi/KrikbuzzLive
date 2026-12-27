
from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import MONGODB_URL, DATABASE_NAME

if not MONGODB_URL:
    raise ValueError("MONGODB_URL is missing from the backend .env file")

client = AsyncIOMotorClient(MONGODB_URL)
db = client[DATABASE_NAME]

users_collection = db["users"]
balls_collection = db["balls"]
predictions_collection = db["predictions"]
chat_collection = db["chat"]
