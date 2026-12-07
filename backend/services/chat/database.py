from motor.motor_asyncio import AsyncIOMotorClient
from .config import settings

client: AsyncIOMotorClient | None = None
db = None

# for connecting to the databse. 
async def connect_db():
    global client, db
    client = AsyncIOMotorClient(settings.MONGO_URI)
    db = client[settings.CHAT_DB_NAME]

    # Creating indexes for fast sidebar & message queries
    await db.conversations.create_index([("user_id", 1), ("updated_at", -1)])
    await db.messages.create_index([("conversation_id", 1), ("created_at", 1)])
    print("✅ Chat MongoDB Connected & Indexed")

# for closing the database. 
async def close_db():
    if client:
        client.close()
        print("🛑 Chat MongoDB Disconnected")

def get_db():
    return db
