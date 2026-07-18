# SpendDNA AI

Upload any bank statement PDF (up to 20MB), extract and categorize transactions, generate AI insights, detect anomalies, and chat with your financial data — with privacy masking before AI processing.

## Stack (locked)

| Layer | Technology |
|-------|------------|
| Frontend | Next.js 15 + TypeScript + Tailwind + shadcn/ui + Recharts + Framer Motion |
| BFF | Next.js Route Handlers |
| AI backend | Python FastAPI |
| Auth | Amazon Cognito (local dev bypass until configured) |
| DB | PostgreSQL + pgvector (Docker local → AWS RDS) |
| Files | MinIO local → AWS S3 |
| Cache | Redis (Docker → ElastiCache) |
| Jobs | Local queue → Amazon SQS |
| LLM | Ollama + Qwen (local/EC2) |

## Quick start (local)

```powershell
# Infra
docker compose -f docker/docker-compose.yml up -d

# API (terminal 1)
cd python-backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8000

# Web (terminal 2)
cd web
npm run dev
```

Open:

- App: http://localhost:3000  
- API docs: http://localhost:8000/docs  
- Health: http://localhost:3000/api/health  
- MinIO console: http://localhost:9001 (`spenddna` / `spenddna_local_minio`)

## Docs

- **[BUILD_GUIDE.md](./BUILD_GUIDE.md)** — full phase-by-phase plan (local vs AWS)  
- **[aws/PHASE1_CHECKLIST.md](./aws/PHASE1_CHECKLIST.md)** — Cognito / RDS / S3 / SQS / EC2 / Vercel  
- Architecture canvas (in Cursor): `canvases/spenddna-aws-architecture.canvas.tsx`

## Repo layout

```text
web/                 Next.js app
python-backend/      FastAPI (parse, mask, categorize, chat, insights)
docker/              Postgres+pgvector, Redis, MinIO
aws/                 AWS checklists
scripts/             Smoke tests
```

## Current status

**Phase 1 foundation scaffolded.** Parser/masker/categorizer/RAG/insights modules exist with working stubs. Complete each phase checklist in `BUILD_GUIDE.md` before expanding features.

## Security

Never commit `.env`, bank PDFs, or AWS keys. LLM paths must only see masked text.
