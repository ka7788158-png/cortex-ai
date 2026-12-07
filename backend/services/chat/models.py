from pydantic import BaseModel, Field
from typing import Optional, Literal, Any

class CreateConversationRequest(BaseModel):
    title: Optional[str] = "New Chat"       # this is the option which is present in the chatgpt -> new chat

class UpdateConversationRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=120)

class AddMessageRequest(BaseModel):
    role: Literal["user", "assistant", "system"]
    content: str = Field(..., min_length=1)
    agent_type: Optional[str] = None          # e.g., "coding", "research", "docs", "visual"
    metadata: Optional[dict[str, Any]] = None # e.g., citations, tool logs, image URLs
