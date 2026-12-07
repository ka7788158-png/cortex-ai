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

---

## Tech Stack

* **API Gateway & Microservices:** Python 3.11+, FastAPI, Uvicorn, HTTPX (Async Reverse Proxy)
* **AI Orchestration:** LangGraph, LangChain, Google Gemini, Tavily Search
* **Authentication & Sessions:** Firebase Admin SDK (Google OAuth), Redis (`redis.asyncio`), `HttpOnly` Cookies
* **Database:** MongoDB Atlas (`motor` async driver), Pydantic v2
* **Frontend:** React, Vite, Tailwind CSS v4, Redux Toolkit, Axios, Firebase JS SDK
* **Deployment:** Docker & Docker Compose

---

## Build Progress

- [x] **Step 1:** Microservices Skeleton & FastAPI Async Reverse Proxy Gateway (`:8000`)
- [x] **Step 2:** Firebase Google OAuth, MongoDB User Store (`:8001`), Redis Sessions & Gateway `protect` Middleware (`/api/me`)
- [x] **Step 3:** React + Vite Frontend (`:5173`), Firebase Client Auth & Redux Toolkit Session Store
- [ ] **Step 4:** Chat Microservice (`:8002`) — Conversations & Message History Persistence
- [ ] **Step 5:** Multi-Agent Service (`:8003`) — LangGraph Router & 6 Specialized Agents (Chat, Search, Coding, PDF, PPT, Image)
- [ ] **Step 6:** Razorpay Credits Integration (`:8004`) & Docker Compose Production Setup

---

## Local Development Setup & How to Run

### 1. Prerequisites
* Python 3.11+ & Node.js 18+
* **Docker Desktop** (for running Redis locally)
* **MongoDB Atlas** cluster URI
* **Firebase Project** with Google Sign-In enabled + `serviceAccountKey.json` placed inside `backend/`

### 2. Environment Configuration

**Backend (`backend/.env`):**
```env
GATEWAY_PORT=8000
AUTH_PORT=8001
AUTH_SERVICE_URL=http://localhost:8001
FRONTEND_URL=http://localhost:5173

MONGO_URI=mongodb+srv://<user>:<password>@<cluster>.mongodb.net/?retryWrites=true&w=majority
REDIS_URL=redis://localhost:6379
FIREBASE_CRED_PATH=serviceAccountKey.json
```

**Frontend (`frontend/.env`):**
```env
VITE_API_BASE_URL=http://localhost:8000/api
VITE_FIREBASE_API_KEY=your_api_key
VITE_FIREBASE_AUTH_DOMAIN=your_project_id.firebaseapp.com
VITE_FIREBASE_PROJECT_ID=your_project_id
VITE_FIREBASE_STORAGE_BUCKET=your_project_id.firebasestorage.app
VITE_FIREBASE_MESSAGING_SENDER_ID=your_sender_id
VITE_FIREBASE_APP_ID=your_app_id
```

### 3. Running the Full Stack (4 Terminals)

```bash
# Terminal 1: Start Redis Container
docker start cortex-redis
# (First-time run: docker run -d --name cortex-redis -p 6379:6379 redis:7-alpine)

# Terminal 2: Start Auth Service (:8001)
cd backend
venv\Scripts\activate
uvicorn services.auth.main:app --port 8001 --reload

# Terminal 3: Start API Gateway (:8000)
cd backend
venv\Scripts\activate
uvicorn gateway.main:app --port 8000 --reload

# Terminal 4: Start React Frontend (:5173)
cd frontend
npm run dev
```

Visit **[http://localhost:5173](http://localhost:5173)** in your browser to sign in with Google and test the stateful Redis session flow.