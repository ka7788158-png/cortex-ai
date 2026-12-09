import os
from dotenv import load_dotenv

load_dotenv()


class Settings: 
    GEMINI_API_KEY : str = os.getenv("GEMINI_API_KEY", "")
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "gemini").lower()
    CHAT_SERVICE_URL: str = os.getenv("CHAT_SERVICE_URL", "http://localhost:8002")
    PORT: int = int(os.getenv("AGENT_PORT", 8003))

settings = Settings()
