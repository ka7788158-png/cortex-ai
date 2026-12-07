import uuid
import json
from fastapi import HTTPException, Response
from services.auth.config.firebase import firebase_admin
from firebase_admin import auth as firebase_auth
from services.auth.config.db import users_collection
from services.auth.models.user import UserSchema
from shared.redis_client import redis_client

SESSION_TTL = 60 * 60 * 24 * 7  # 7 days in seconds
# this tells that after login one time , for how many days we need to remember it ?? or for how many days we want it to remember whole login id and everything

async def login_user(token: str, response: Response):
    try:
        # 1. Verify the Firebase ID Token sent from React frontend
        decoded_token = firebase_auth.verify_id_token(token)
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Invalid Firebase token: {str(e)}")

    firebase_uid = decoded_token["uid"]
    name = decoded_token.get("name", "User")
    email = decoded_token.get("email", "")
    avatar = decoded_token.get("picture", "")

    # 2. Check if user already exists in MongoDB; if not, create them
    existing_user = await users_collection.find_one({"firebase_uid": firebase_uid})

    if existing_user:
        user_id = str(existing_user["_id"])
        user_data = {
            "user_id": user_id,
            "firebase_uid": existing_user["firebase_uid"],
            "name": existing_user["name"],
            "email": existing_user["email"],
            "avatar": existing_user.get("avatar", ""),
            "credits": existing_user.get("credits", 50),
        }
    else:
        new_user = UserSchema(
            firebase_uid=firebase_uid,
            name=name,
            email=email,
            avatar=avatar,
        )
        result = await users_collection.insert_one(new_user.model_dump())
        user_id = str(result.inserted_id)
        user_data = {
            "user_id": user_id,
            "firebase_uid": firebase_uid,
            "name": name,
            "email": email,
            "avatar": avatar,
            "credits": 50,
        }

    # 3. Create a unique Session ID and store user data in Redis
    session_id = str(uuid.uuid4())
    await redis_client.setex(f"session:{session_id}", SESSION_TTL, json.dumps(user_data))

    # 4. Set HttpOnly cookie in the browser
    response.set_cookie(
        key="session_id",
        value=session_id,
        httponly=True,
        samesite="lax",
        secure=False,  # Set True in production (HTTPS)
        max_age=SESSION_TTL,
    )

    return {"message": "Login successful", "user": user_data}


async def logout_user(session_id: str | None, response: Response):
    if session_id:
        await redis_client.delete(f"session:{session_id}")
    response.delete_cookie(key="session_id")
    return {"message": "Logged out successfully"}
