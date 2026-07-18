# SpendDNA AI — End-to-End Build Guide

**Architecture is locked.** Build in phases. Finish each phase checklist before coding the next.

This repo is a monorepo:

```text
SpendDNA-AI/
  web/                 Next.js 15 (Vercel)
  python-backend/      FastAPI AI service (local → EC2)
  docker/              Local Postgres+pgvector, Redis, MinIO
  aws/                 AWS click-by-click checklist
  scripts/             Helper scripts
  BUILD_GUIDE.md       You are here
```

---

## What runs WHERE

| Work | Do it **locally** | Do it on **AWS** |
|------|-------------------|------------------|
| Write Next.js + FastAPI code | ✅ Always | Deploy only |
| Postgres + pgvector | Docker Compose | RDS PostgreSQL + pgvector |
| Redis | Docker Compose | ElastiCache |
| PDF object storage | MinIO (Docker) | S3 private bucket |
| Job queue | Local stub → BullMQ/Redis | SQS |
| Auth | Dev bypass (empty Cognito env) | Amazon Cognito |
| LLM / embeddings | Ollama on your PC | Ollama on EC2 (or vLLM later) |
| Frontend hosting | `npm run dev` | Vercel |
| AI backend hosting | `uvicorn` on :8000 | EC2 (ECS later) |

**Rule:** Browser → Next.js Route Handlers only. FastAPI / RDS / S3 / Redis / Ollama are never called from the browser with secrets.

---

## Prerequisites (install once on your machine)

Do these **locally** before Phase 1:

1. **Node.js 20+** — you have v26 ✅  
2. **Python 3.11+** — you have 3.11 ✅  
3. **Git** ✅  
4. **Docker Desktop** — you have Docker 27 ✅ — keep it running  
5. **AWS CLI** — installed ✅ — configure later with `aws configure`  
6. **Ollama** — **not installed yet** → https://ollama.com/download (needed by Phase 5; can install anytime)  
7. Optional for OCR: [Tesseract](https://github.com/UB-Mannheim/tesseract/wiki) + Poppler (Phase 2)

---

# PHASE 1 — Foundation (NOW)

### Goal
App boots, health checks pass, schema exists, secrets stay in `.env`.

### Local steps (do these now)

```powershell
# 1) From repo root — start infrastructure
docker compose -f docker/docker-compose.yml up -d

# 2) Create MinIO bucket (once MinIO is healthy)
# Open http://localhost:9001
# Login: spenddna / spenddna_local_minio
# Create bucket: spenddna-statements

# 3) Backend
cd python-backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8000

# 4) Frontend (new terminal)
cd web
npm run dev
```

### Verify Phase 1

| Check | URL / command | Expect |
|-------|---------------|--------|
| FastAPI health | http://localhost:8000/health | `"status":"ok"` |
| FastAPI docs | http://localhost:8000/docs | Swagger UI |
| Next health | http://localhost:3000/api/health | `ok: true`, AI reachable |
| Home | http://localhost:3000 | SpendDNA landing |
| Dashboard scaffold | http://localhost:3000/dashboard | Section placeholders |
| Mask API | POST `/api/mask-categorize` with `{"description":"Swiggy 987654321012","amount":-550}` | masked + Food category |

### AWS steps for Phase 1 (accounts only — no deploy yet)

Follow `aws/PHASE1_CHECKLIST.md`:

1. Create AWS account / IAM user (never commit keys).  
2. Create Cognito User Pool + App Client (SPA).  
3. Note region (recommend `ap-south-1`).  
4. Create empty private S3 bucket name plan (create bucket in Phase 2).  
5. Decide RDS instance class later (db.t4g.micro for hackathon).

Fill Cognito IDs into `web/.env.local` only when ready to leave dev bypass.

### Phase 1 done when
- [ ] Docker Postgres / Redis / MinIO healthy  
- [ ] FastAPI `/health` OK  
- [ ] Next `/api/health` shows AI reachable  
- [ ] Schema loaded (`docker/init/01_schema.sql`)  
- [ ] You understand local vs AWS map above  

---

# PHASE 2 — PDF Processing

### Build (code in repo stubs already started)
1. `POST /api/uploads` Route Handler: validate PDF + ≤20MB, create `statements` row, return S3/MinIO presigned PUT.  
2. Client uploads file directly to storage.  
3. Enqueue job (`QUEUE_MODE=local` Redis list, later SQS).  
4. FastAPI worker: download → `parser/extract.py` → `masking/pii.py` → write transactions.  
5. Update statement `status` to `ready` / `failed`.

### Local
- Use MinIO + local queue stub.  
- Test with `/v1/parse/upload-test` (already implemented) before full S3 flow.

### AWS
- Create private S3 bucket + block public access.  
- IAM role/user for Next (presign) + EC2 (get object).  
- Create SQS queue `spenddna-parse-jobs`.  
- Set `QUEUE_MODE=aws` and `AWS_SQS_QUEUE_URL`.

### Phase 2 done when
- [ ] Real PDF produces transaction rows in Postgres  
- [ ] Sensitive fields masked in DB (`description_masked`)  
- [ ] Raw PDF only in S3/MinIO, not in git  

---

# PHASE 3 — Categorization

### Build
1. Expand `categorizer/rules.py` (30–40 categories — taxonomy in `web/lib/categories.ts`).  
2. Embedding similarity (BGE / `nomic-embed-text` via Ollama).  
3. LLM fallback only if still unknown.  
4. Persist `category`, `subcategory`, `categorization_method`.

### Local
```powershell
ollama pull qwen2.5:7b
ollama pull nomic-embed-text
```

### AWS
Same models on EC2 with Ollama. No OpenAI.

### Phase 3 done when
- [ ] Swiggy/Amazon/etc. hit merchant rules (no LLM)  
- [ ] Unknown merchants get embedding or LLM labels  
- [ ] Dashboard can filter by category  

---

# PHASE 4 — Dashboard

### Build in `web/app/dashboard`
Order: Snapshot → Income vs Expense → Category Breakdown → Monthly/Quarterly Trends → Top Merchants → Recurring → Unusual → Budget → Savings → Health Score → Insights → Chat.

Use **Recharts** + **shadcn/ui**. APIs: Next Route Handlers reading RDS (or proxy FastAPI aggregations).

### Local vs AWS
Same UI code. Point `DATABASE_URL` at Docker locally, RDS in prod.

---

# PHASE 5 — AI products

### Build
1. Insights engine + Qwen narrative copy.  
2. RAG chat: embed question → pgvector → masked context → Ollama.  
3. Health score weights (already stubbed).  
4. Anomaly rules (3× category avg, new merchant, night txn, duplicates).  
5. Redis cache for insights/chat.

### Local
Ollama on laptop. Redis Docker.

### AWS
Ollama on EC2. ElastiCache Redis. Keep prompts free of raw PII.

---

# PHASE 6 — Production

### Local hardening
- Tests for masker + categorizer  
- Load a 20MB PDF  
- Error states on dashboard  

### AWS deploy
1. **Vercel** — import GitHub repo, root `web/`, set env vars.  
2. **EC2** — Ubuntu, Docker or systemd for FastAPI + Ollama.  
3. **RDS** — restore schema from `docker/init/01_schema.sql`.  
4. **S3 + SQS + Cognito + ElastiCache** wired.  
5. HTTPS only. Rotate `AI_BACKEND_INTERNAL_SECRET`.

---

## Daily local startup (cheat sheet)

```powershell
docker compose -f docker/docker-compose.yml up -d
cd python-backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8000
# new terminal
cd web
npm run dev
```

## Never commit
- `.env`, `.env.local`, AWS keys, Cognito secrets, real bank PDFs

---

## Recommended coding order inside each phase
1. Contract (types + API shape)  
2. Happy path  
3. Validation / errors  
4. Wire UI  
5. Only then polish animations  

When stuck, re-open the architecture canvas and check the responsibility table — do not put parse/LLM logic in Vercel Route Handlers beyond auth + enqueue + thin proxy.
