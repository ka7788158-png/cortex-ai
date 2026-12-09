import httpx
from fastapi import FastAPI, Header, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional

from .config import settings
from .graph import cortex_graph

app = FastAPI(title="Cortex AI - Multi-Agent Orchestrator")

class RunAgentRequest(BaseModel):
    prompt: str = Field(..., min_length=1)
    conversation_id: Optional[str] = None
    mode: str = "auto"  # "auto" | "coding" | "research" | "document" | "visual"

@app.get("/health")
async def health():
    return {"status": "ok", "service": "agent", "provider": settings.LLM_PROVIDER}

@app.post("/run")
async def run_agent(
    payload: RunAgentRequest,
    x_user_id: str | None = Header(default=None),
):
    if not x_user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-User-Id header from Gateway",
        )

    headers = {"X-User-Id": x_user_id}

    async with httpx.AsyncClient(timeout=30.0) as client:
        conversation_id = payload.conversation_id

        # 1. Auto-create conversation if starting a fresh chat
        if not conversation_id:
            conv_res = await client.post(
                f"{settings.CHAT_SERVICE_URL}/conversations",
                headers=headers,
                json={"title": "New Chat"},
            )
            if conv_res.status_code != 201:
                raise HTTPException(status_code=502, detail="Failed to create conversation")
            conversation_id = conv_res.json()["id"]

        # 2. Fetch existing conversation history for multi-turn context
        hist_res = await client.get(
            f"{settings.CHAT_SERVICE_URL}/conversations/{conversation_id}/messages",
            headers=headers,
        )
        if hist_res.status_code != 200:
            raise HTTPException(status_code=404, detail="Conversation not found")
        history = hist_res.json().get("messages", [])

        # 3. Persist the user prompt in Chat Service
        user_msg_res = await client.post(
            f"{settings.CHAT_SERVICE_URL}/conversations/{conversation_id}/messages",
            headers=headers,
            json={"role": "user", "content": payload.prompt},
        )
        user_message = user_msg_res.json()

        # 4. Run LangGraph Multi-Agent Router + Specialist
        try:
            graph_output = await cortex_graph.ainvoke({
                "prompt": payload.prompt,
                "history": history,
                "requested_mode": payload.mode,
                "selected_agent": "",
                "response": "",
            })
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Agent execution failed: {str(e)}")

        selected_agent = graph_output["selected_agent"]
        ai_reply = graph_output["response"]

        # 5. Persist the AI response in Chat Service
        ai_msg_res = await client.post(
            f"{settings.CHAT_SERVICE_URL}/conversations/{conversation_id}/messages",
            headers=headers,
            json={
                "role": "assistant",
                "content": ai_reply,
                "agent_type": selected_agent,
            },
        )
        assistant_message = ai_msg_res.json()

    return {
        "conversation_id": conversation_id,
        "agent_used": selected_agent,
        "user_message": user_message,
        "assistant_message": assistant_message,
    }
