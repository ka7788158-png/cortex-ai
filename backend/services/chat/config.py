# creating a new database named as -> cortex_chat

import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    MONGO_URI: str = os.getenv("MONGO_URI", "")
    CHAT_DB_NAME: str = os.getenv("CHAT_DB_NAME", "cortex_chat")
    PORT: int = int(os.getenv("CHAT_PORT", 8002))

settings = Settings()
