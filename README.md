# Cortex AI — Multi-Agent AI Platform (Python Microservices)

A production-ready, multi-agent AI workspace built with a **Python FastAPI microservices architecture**, **LangGraph** agent orchestration, **Redis** stateful session management, **MongoDB**, **Firebase Google OAuth**, and a **React + Redux Toolkit** frontend.

## System Architecture

```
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

## Tech Stack

* **API Gateway & Microservices:** Python 3.11+, FastAPI, Uvicorn, HTTPX (Async Reverse Proxy)

* **AI Orchestration:** LangGraph, LangChain, Google Gemini, Tavily Search

* **Authentication & Sessions:** Firebase Admin SDK (Google OAuth), Redis (`redis.asyncio`), `HttpOnly` Cookies

* **Database:** MongoDB Atlas (`motor` async driver), Pydantic v2

* **Frontend:** React, Vite, Tailwind CSS, Redux Toolkit, Firebase JS SDK

* **Deployment:** Docker & Docker Compose

## Build Progress

* \[x\] **Step 1:** Microservices Skeleton & FastAPI Async Reverse Proxy Gateway (`:8000`)

* \[x\] **Step 2:** Firebase Google Auth, MongoDB User Store (`:8001`), Redis Sessions & Gateway `protect` Middleware (`/api/me`)

* \[ \] **Step 3:** React + Vite Frontend, Firebase Client Auth & Redux Toolkit Store

* \[ \] **Step 4:** Chat Microservice (`:8002`) — Conversations & Message History Persistence

* \[ \] **Step 5:** Multi-Agent Service (`:8003`) — LangGraph Router & 6 Specialized Agents (Chat, Search, Coding, PDF, PPT, Image)

* \[ \] **Step 6:** Razorpay Credits Integration (`:8004`) & Docker Compose Production Setup

## Local Development Setup

### 1. Prerequisites

* Python 3.11+ & Node.js 18+

* Running **Redis** instance on `localhost:6379`

* **MongoDB Atlas** cluster URI

* **Firebase Project** with Google Sign-In enabled + `serviceAccountKey.json` placed inside `backend/`

### 2. Backend Setup

```
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt


```

Create `backend/.env`:

```
GATEWAY_PORT=8000
AUTH_PORT=8001
AUTH_SERVICE_URL=http://localhost:8001
FRONTEND_URL=http://localhost:5173

MONGO_URI=mongodb+srv://<user>:<password>@<cluster>.mongodb.net/?retryWrites=true&w=majority
REDIS_URL=redis://localhost:6379
FIREBASE_CRED_PATH=serviceAccountKey.json


```

Start the microservices (in separate terminals):

```
# Terminal 1: Auth Service
uvicorn services.auth.main:app --port 8001 --reload

# Terminal 2: API Gateway
uvicorn gateway.main:app --port 8000 --reload


```
