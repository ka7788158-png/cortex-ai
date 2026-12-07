from fastapi import APIRouter, Response, Cookie
from pydantic import BaseModel
from services.auth.controllers.auth_controller import login_user, logout_user

router = APIRouter()

class LoginPayload(BaseModel):
    token: str

@router.post("/login")
async def login_route(payload: LoginPayload, response: Response):
    return await login_user(payload.token, response)

@router.get("/logout")
async def logout_route(response: Response, session_id: str | None = Cookie(default=None)):
    return await logout_user(session_id, response)
