import os
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
client = AsyncIOMotorClient(MONGO_URI)

# Using 'cortex_auth' database as he separates DBs per microservice
db = client["cortex_auth"]
users_collection = db["users"]

async def connect_db():
    try:
        # Ping MongoDB to verify connection on startup
        await client.admin.command("ping")
        print("✅ Auth MongoDB Connected")
    except Exception as e:
        print(f"❌ Auth DB Error: {e}")
