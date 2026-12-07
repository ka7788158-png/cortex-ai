from contextlib import asynccontextmanager
from datetime import datetime, timezone
from bson import ObjectId
from fastapi import FastAPI, Header, HTTPException, status

from .database import connect_db, close_db, get_db
from .models import (
    CreateConversationRequest,
    UpdateConversationRequest,
    AddMessageRequest,
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_db()
    yield
    await close_db()

app = FastAPI(title="Cortex AI - Chat Service", lifespan=lifespan)

def serialize_doc(doc: dict) -> dict:
    doc["id"] = str(doc.pop("_id"))
    return doc

def validate_object_id(id_str: str, label: str = "ID") -> ObjectId:
    if not ObjectId.is_valid(id_str):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid {label} format",
        )
    return ObjectId(id_str)

def require_user_id(x_user_id: str | None) -> str:
    if not x_user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-User-Id header from Gateway",
        )
    return x_user_id

@app.get("/health")
async def health():
    return {"status": "ok", "service": "chat"}

# 1. List all conversations for the logged-in user (newest first)
@app.get("/conversations")
async def list_conversations(x_user_id: str | None = Header(default=None)):
    user_id = require_user_id(x_user_id)
    db = get_db()

    cursor = db.conversations.find({"user_id": user_id}).sort("updated_at", -1)
    conversations = [serialize_doc(doc) async for doc in cursor]
    return {"conversations": conversations}

# 2. Create a new conversation
@app.post("/conversations", status_code=status.HTTP_201_CREATED)
async def create_conversation(
    payload: CreateConversationRequest,
    x_user_id: str | None = Header(default=None),
):
    user_id = require_user_id(x_user_id)
    db = get_db()
    now = datetime.now(timezone.utc)

    doc = {
        "user_id": user_id,
        "title": payload.title or "New Chat",
        "created_at": now,
        "updated_at": now,
    }
    result = await db.conversations.insert_one(doc)
    doc["_id"] = result.inserted_id
    return serialize_doc(doc)

# 3. Get all messages inside a conversation
@app.get("/conversations/{conversation_id}/messages")
async def get_messages(
    conversation_id: str,
    x_user_id: str | None = Header(default=None),
):
    user_id = require_user_id(x_user_id)
    conv_oid = validate_object_id(conversation_id, "conversation_id")
    db = get_db()

    # Verify ownership first
    conv = await db.conversations.find_one({"_id": conv_oid, "user_id": user_id})
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")

    cursor = db.messages.find({"conversation_id": conversation_id}).sort("created_at", 1)
    messages = [serialize_doc(msg) async for msg in cursor]
    return {"conversation": serialize_doc(conv), "messages": messages}

# 4. Append a message to a conversation (and auto-title on first user message)
@app.post("/conversations/{conversation_id}/messages", status_code=status.HTTP_201_CREATED)
async def add_message(
    conversation_id: str,
    payload: AddMessageRequest,
    x_user_id: str | None = Header(default=None),
):
    user_id = require_user_id(x_user_id)
    conv_oid = validate_object_id(conversation_id, "conversation_id")
    db = get_db()

    conv = await db.conversations.find_one({"_id": conv_oid, "user_id": user_id})
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")

    now = datetime.now(timezone.utc)
    msg_doc = {
        "conversation_id": conversation_id,
        "user_id": user_id,
        "role": payload.role,
        "content": payload.content,
        "agent_type": payload.agent_type,
        "metadata": payload.metadata or {},
        "created_at": now,
    }
    res = await db.messages.insert_one(msg_doc)
    msg_doc["_id"] = res.inserted_id

    # Auto-generate conversation title from the first user prompt if still "New Chat"
    update_fields: dict = {"updated_at": now}
    if conv.get("title") == "New Chat" and payload.role == "user":
        clean_title = payload.content.strip().replace("\n", " ")[:48]
        update_fields["title"] = clean_title + ("..." if len(payload.content.strip()) > 48 else "")

    await db.conversations.update_one({"_id": conv_oid}, {"$set": update_fields})
    return serialize_doc(msg_doc)

# 5. Rename a conversation
@app.patch("/conversations/{conversation_id}")
async def rename_conversation(
    conversation_id: str,
    payload: UpdateConversationRequest,
    x_user_id: str | None = Header(default=None),
):
    user_id = require_user_id(x_user_id)
    conv_oid = validate_object_id(conversation_id, "conversation_id")
    db = get_db()

    result = await db.conversations.update_one(
        {"_id": conv_oid, "user_id": user_id},
        {"$set": {"title": payload.title, "updated_at": datetime.now(timezone.utc)}},
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Conversation not found")

    return {"message": "Conversation renamed", "title": payload.title}

# 6. Delete a conversation and all its messages
@app.delete("/conversations/{conversation_id}")
async def delete_conversation(
    conversation_id: str,
    x_user_id: str | None = Header(default=None),
):
    user_id = require_user_id(x_user_id)
    conv_oid = validate_object_id(conversation_id, "conversation_id")
    db = get_db()

    result = await db.conversations.delete_one({"_id": conv_oid, "user_id": user_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Conversation not found")

    await db.messages.delete_many({"conversation_id": conversation_id})
    return {"message": "Conversation deleted"}
