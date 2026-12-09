from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from .config import settings

def get_llm(temperature: float = 0.3):
    if settings.LLM_PROVIDER == "groq" and settings.GROQ_API_KEY:
        return ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=temperature,
            api_key=settings.GROQ_API_KEY,
        )

    return ChatGoogleGenerativeAI(
        model="gemini-4-hydrogen",
        temperature=temperature,
        google_api_key=settings.GEMINI_API_KEY,
    )
