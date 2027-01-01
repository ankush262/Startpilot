# Startpilot

AI Cofounder — a founder workspace connecting startup research, idea validation, business planning, project execution, and software MVP planning in one persistent project environment.

## Project Structure

```text
Startpilot/
├── frontend/               # React + Vite frontend
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── layouts/
│   │   ├── hooks/
│   │   ├── services/
│   │   ├── store/
│   │   ├── context/
│   │   ├── assets/
│   │   ├── styles/
│   │   ├── routes/
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── backend/                # FastAPI backend
│   ├── app/
│   │   ├── api/            # API routes
│   │   ├── core/           # Configuration and security
│   │   ├── models/         # Database models
│   │   ├── schemas/        # Pydantic schemas
│   │   ├── services/       # Business logic
│   │   ├── repositories/   # Database operations
│   │   ├── agents/         # Specialist capabilities
│   │   ├── orchestrator/   # Workflow engine
│   │   ├── tools/          # Research and external tools
│   │   ├── rag/            # Retrieval and document processing
│   │   ├── workers/        # Background jobs
│   │   ├── integrations/   # External integrations
│   │   └── main.py
│   ├── tests/
│   ├── alembic/
│   └── requirements.txt
├── database/               # SQL migrations, seeds, and schemas
│   ├── migrations/
│   ├── seeds/
│   └── schema/
├── docs/                   # Architecture and specification documents
├── infrastructure/         # Docker, scripts, and monitoring configs
│   ├── docker/
│   ├── scripts/
│   └── monitoring/
├── .env.example
├── .gitignore
├── docker-compose.yml
└── README.md
```

## Run locally

Start the backend and frontend in separate terminals without Docker:

```bash
cd backend
.venv/bin/uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

```bash
cd frontend
npm run dev -- --host 0.0.0.0
```

The frontend is available at `http://localhost:5173`, and the backend API
documentation is at `http://localhost:8000/docs`. Backend agent reports are
stored in `backend/agent_runs.sqlite3` by default; set `AGENT_RUNS_DB_PATH` to
choose another persistent SQLite path. The API exposes each project's recent
run history at `/api/v1/agents/projects/{project_id}/runs`.
