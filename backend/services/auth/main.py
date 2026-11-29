import os 
from dotenv import load_dotenv
from fastapi import FastAPI

load_dotenv()

app = FastAPI(title = "Cortex AI - Auth Service")

@app.get("/")
async def health_check(): # checking that everything working fine or not ?? 
    return {"message": "Hello from Auth Service", "port": os.getenv("AUTH_PORT", 8001)}
