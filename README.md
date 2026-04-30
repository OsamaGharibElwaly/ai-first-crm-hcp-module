# AI-First CRM (HCP Interaction Module)

Full Stack AI-first CRM assignment implementation for HCP interaction workflows.

## Tech Stack

- React + Redux Toolkit
- FastAPI
- LangGraph
- PostgreSQL (Docker) / SQLite (local fallback)
- Docker Compose

## Repository Structure

- `frontend/` React + Redux UI
- `backend/app/` FastAPI API layer
- `backend/agent/langgraph/` LangGraph orchestration
- `backend/tools/` Tool implementations (log/edit/history/summarize/follow-up)
- `backend/db/` Connection, models, repository
- `docker-compose.yml`

## Architecture

User -> Frontend -> FastAPI -> LangGraph Agent -> Tools -> DB -> Response -> Frontend

### LangGraph behavior

- Intent routing: `log`, `edit`, `history`, `summarize`, `follow_up`
- Tool-first deterministic execution
- Single response per request
- History/summarize/follow-up grounded on DB rows

## Setup (Evaluator Friendly)

1. Add `.env` at repo root:

```env
GROQ_API_KEY=your_key_here
GROQ_MODEL=llama-3.3-70b-versatile
```

2. Run everything:

```bash
docker-compose up --build
```

Services:

- Frontend: `http://localhost:3000`
- Backend: `http://localhost:8000`
- Postgres: `localhost:5432`

## Local Run (without Docker)

### Backend

```bash
cd backend
python -m pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## API Overview

- `POST /log-interaction`
- `POST /chat-interaction`
- `PUT /edit-interaction`
- `GET /interaction-history/{hcp_id}`

## Features

- Log Interaction (Form + Chat entry)
- Edit Interaction
- HCP History Retrieval
- Interaction Summarization
- Follow-up Suggestion

## Demo Script (10-15 min)

1. Form mode: submit a new interaction (shows confirmation + ID).
2. Chat mode: `What is the history of Dr. Ahmed El-Sayed?`
3. Chat mode: `Summarize my last interaction with Dr. Ahmed El-Sayed`
4. Chat mode: `Suggest follow up for Dr. Ahmed El-Sayed`
5. Edit API: update by interaction ID using `/edit-interaction`
6. Confirm persistence via `/interaction-history/{hcp_id}`

## Sample Test Data

Use this payload for `/log-interaction`:

```json
{
  "hcpId": "Dr. Ahmed El-Sayed",
  "hcpName": "Dr. Ahmed El-Sayed",
  "date": "2026-04-30",
  "notes": "Discussed hypertension management and adherence.",
  "products": ["Cardiovex XR", "Hypertenol Plus"],
  "outcome": "Follow-up in 2 weeks"
}
```

## Submission Notes

- One-command startup supported with `docker-compose up --build`
- Deterministic intent handling and single clean response per request
- Consistent HCP normalization in insert + retrieval paths
