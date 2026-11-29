import os 
import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, Request, Response, HTTPException
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

app = FastAPI(title="Cortex AI - API Gateway")

# Allow frontend to send cookies (withCredentials: true)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("FRONTEND_URL", "http://localhost:5173")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registry of internal microservices
SERVICE_MAP = {
    "auth": os.getenv("AUTH_SERVICE_URL", "http://localhost:8001"),
}

@app.get("/")
async def gateway_root():
    return {"message": "Hello from Gateway", "port": os.getenv("GATEWAY_PORT", 8000)}

# Dynamic Reverse Proxy: /api/{service}/{path} -> http://localhost:800X/{path}
@app.api_route("/api/{service}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
@app.api_route("/api/{service}/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def reverse_proxy(service: str, request: Request, path: str = ""):
    if service not in SERVICE_MAP:
        raise HTTPException(status_code=404, detail=f"Service '{service}' not found")

    target_base = SERVICE_MAP[service]
    target_url = f"{target_base}/{path}" if path else f"{target_base}/"

    # Copy headers and remove 'host' so the target service accepts the request cleanly
    headers = dict(request.headers)
    headers.pop("host", None)
    body = await request.body()

    async with httpx.AsyncClient(timeout=60.0) as client:
        upstream_response = await client.request(
            method=request.method,
            url=target_url,
            params=request.query_params,
            content=body,
            headers=headers,
        )

    # Return the exact response, status code, and cookies from the microservice back to the user
    response = Response(
        content=upstream_response.content,
        status_code=upstream_response.status_code,
        media_type=upstream_response.headers.get("content-type"),
    )
    if "set-cookie" in upstream_response.headers:
        response.headers["set-cookie"] = upstream_response.headers["set-cookie"]

    return response
