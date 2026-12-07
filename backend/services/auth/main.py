import os
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import FastAPI
from services.auth.config.db import connect_db
from services.auth.routes.auth_routes import router as auth_router

load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_db()
    yield

app = FastAPI(title="Cortex AI - Auth Service", lifespan=lifespan)

@app.get("/")
async def health_check():
    return {"message": "Hello from Auth Service", "port": os.getenv("AUTH_PORT", 8001)}

app.include_router(auth_router)
