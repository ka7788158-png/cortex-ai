import os
import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, Request, Response, HTTPException, Depends, Cookie
from fastapi.middleware.cors import CORSMiddleware
from gateway.middleware import protect

load_dotenv()

app = FastAPI(title="Cortex AI - API Gateway")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("FRONTEND_URL", "http://localhost:5173")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SERVICE_MAP = {
    "auth": os.getenv("AUTH_SERVICE_URL", "http://localhost:8001"),
    "chat": os.getenv("CHAT_SERVICE_URL", "http://localhost:8002"),
    "agent": os.getenv("AGENT_SERVICE_URL", "http://localhost:8003"),
}

@app.get("/")
async def gateway_root():
    return {"message": "Hello from Gateway", "port": os.getenv("GATEWAY_PORT", 8000)}

# Protected route: fetches current logged-in user directly from Redis
@app.get("/api/me")
async def get_current_user(current_user: dict = Depends(protect)):
    return {"user": current_user}

# Dynamic Reverse Proxy
@app.api_route("/api/{service}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
@app.api_route("/api/{service}/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def reverse_proxy(
    service: str,
    request: Request,
    path: str = "",
    session_id: str | None = Cookie(default=None),
):
    if service not in SERVICE_MAP:
        raise HTTPException(status_code=404, detail=f"Service '{service}' not found")

    headers = dict(request.headers)
    headers.pop("host", None)

    # Public routes (login/logout) bypass protect; all other routes require valid Redis session
    is_public = service == "auth" and path in ("login", "logout", "")
    if not is_public:
        current_user = await protect(session_id)
        # Forward internal user_id to downstream services (Chat, Agent, Billing)
        headers["X-User-Id"] = current_user["user_id"]

    target_base = SERVICE_MAP[service]
    target_url = f"{target_base}/{path}" if path else f"{target_base}/"
    body = await request.body()

    async with httpx.AsyncClient(timeout=60.0) as client:
        upstream_response = await client.request(
            method=request.method,
            url=target_url,
            params=request.query_params,
            content=body,
            headers=headers,
        )

    response = Response(
        content=upstream_response.content,
        status_code=upstream_response.status_code,
        media_type=upstream_response.headers.get("content-type"),
    )
    if "set-cookie" in upstream_response.headers:
        response.headers["set-cookie"] = upstream_response.headers["set-cookie"]

    return response
