
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr, Field
from pymongo.errors import DuplicateKeyError

from app.core.database import users_collection
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token
)

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


class SignupRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)
    name: str = Field(min_length=2, max_length=50)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


@router.post("/signup")
async def signup(data: SignupRequest):
    email = str(data.email).lower()

    user = {
        "name": data.name.strip(),
        "email": email,
        "password": hash_password(data.password),
        "role": "fan"
    }

    try:
        result = await users_collection.insert_one(user)
    except DuplicateKeyError:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    user_id = str(result.inserted_id)
    token = create_access_token(user_id, "fan")

    return {
        "token": token,
        "user": {
            "id": user_id,
            "name": user["name"],
            "email": email,
            "role": "fan"
        }
    }


@router.post("/login")
async def login(data: LoginRequest):
    email = str(data.email).lower()

    user = await users_collection.find_one({"email": email})

    if not user or not verify_password(
        data.password, user["password"]
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    user_id = str(user["_id"])
    token = create_access_token(user_id, user["role"])

    return {
        "token": token,
        "user": {
            "id": user_id,
            "name": user["name"],
            "email": email,
            "role": user["role"]
        }
    }
