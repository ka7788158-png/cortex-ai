# Cortex AI — Multi-Agent AI Platform (Python Microservices)

A production-ready, multi-agent AI workspace built with a **Python FastAPI microservices architecture**, **LangGraph** agent orchestration, **Redis** stateful session management, **MongoDB**, **Firebase Google OAuth**, and a **React + Redux Toolkit** frontend.

---

## System Architecture

```text
                            ┌──────────────────────────┐
                            │   React + Vite Frontend  │
                            │  (Redux Toolkit + Axios) │
                            └────────────┬─────────────┘
                                         │  HttpOnly Session Cookie
                                         ▼
        ┌──────────────────────────────────────────────────────────────────────┐
        │                      API GATEWAY (FastAPI :8000)                     │
        │  • Single entry point & CORS boundary                                │
        │  • Validates session_id cookie against Redis (~1ms in-memory check)  │
        │  • Injects verified `X-User-Id` header into downstream requests      │
        └───────┬───────────────────┬───────────────────┬──────────────────┬───┘
                │                   │                   │                  │
                ▼                   ▼                   ▼                  ▼
        ┌───────────────┐   ┌───────────────┐   ┌───────────────┐  ┌───────────────┐
        │ Auth Service  │   │ Chat Service  │   │ Agent Service │  │Billing Service│
        │ (FastAPI:8001)│   │ (FastAPI:8002)│   │ (FastAPI:8003)│  │ (FastAPI:8004)│
        └───────┬───────┘   └───────┬───────┘   └───────┬───────┘  └───────────────┘
                │                   │                   │
                ▼                   ▼                   ▼
        [ MongoDB ]         [ MongoDB ]       [ LangGraph ]
        (Users & Credits)   (Chats & Msgs)   (Chat, Search, Code,
                                            PDF, PPT, Image)

```

