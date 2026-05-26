# Startup KPI Dashboard

AI-powered full-stack dashboard for tracking startup metrics, forecasting runway, and generating insights.

## Tech Stack

- **Backend**: FastAPI, SQLAlchemy, SQLite, JWT Auth, bcrypt
- **Frontend**: Next.js 14 (App Router), Tailwind CSS, shadcn/ui, Recharts
- **AI**: Multi-provider LLM (Groq, OpenRouter, OpenAI, Gemini) with fallback chain

## Setup

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate      # Windows
source .venv/bin/activate   # macOS/Linux
pip install -r requirements.txt
```

Create `backend/.env`:
```
SECRET_KEY=your-secret-key
GROQ_API_KEY=your-key
OPENROUTER_API_KEY=your-key
OPENAI_API_KEY=your-key
GEMINI_API_KEY=your-key
```

Run:
```bash
uvicorn main:app --port 9000
```

### Frontend

```bash
cd frontend
npm install
```

Create `frontend/.env.local`:
```
NEXT_PUBLIC_API_URL=http://localhost:9000
```

Run:
```bash
npm run dev
```

## Features

- JWT authentication with role-based access (user/admin)
- Monthly metric data entry (MRR, churn, CAC, burn rate, etc.)
- KPI calculations with sliding window analysis
- Revenue/growth/churn/efficiency charts
- Cohort retention analysis
- Scenario builder with break-even/cash-out forecasting
- AI health checks and Q&A chat
- PDF report export
- Multi-provider LLM with encrypted API key storage
- Admin dashboard with user management

## API Tests

```bash
cd backend
.venv\Scripts\python.exe test_api.py
```

32 tests covering auth, metrics, analytics, cohorts, scenarios, insights, export, and admin endpoints.
