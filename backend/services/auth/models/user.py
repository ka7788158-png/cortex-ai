from datetime import datetime, timezone
from pydantic import BaseModel, Field

class UserSchema(BaseModel):
    firebase_uid: str
    name: str
    email: str
    avatar: str = ""
    credits: int = 50  # Free starter credits for AI agents
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
