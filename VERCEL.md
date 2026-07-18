# Deploy SpendDNA AI to Vercel

This repo is a **monorepo**. Vercel hosts the **Next.js frontend** in `web/`.

The **FastAPI backend** (PDF parse, Postgres, Ollama) runs separately — locally or on Railway/Render/EC2.

## 1. Import GitHub repo on Vercel

1. Go to [vercel.com/new](https://vercel.com/new)
2. Sign in with **GitHub**
3. Import **`0910diyasukla/SpendDNA-AI`**
4. Set **Root Directory** → `web` (click Edit)
5. Framework Preset: **Next.js** (auto-detected)
6. Add **Environment Variables** (see below)
7. Click **Deploy**

## 2. Required Vercel environment variables

| Variable | Example | Notes |
|----------|---------|-------|
| `AI_BACKEND_URL` | `https://your-api.onrender.com` | Public URL of FastAPI backend |
| `AI_BACKEND_INTERNAL_SECRET` | `your-long-random-secret` | Must match backend `.env` |
| `NEXT_PUBLIC_APP_URL` | `https://your-app.vercel.app` | Your Vercel URL after first deploy |
| `MAX_UPLOAD_BYTES` | `20971520` | Optional |

Leave Cognito vars empty for dev-bypass auth (Phase 1).

## 3. After deploy

- App URL: `https://<project>.vercel.app`
- Health check: `https://<project>.vercel.app/api/health`
- Dashboard: `https://<project>.vercel.app/dashboard`

Upload/PDF features need a **live FastAPI backend** reachable from Vercel (not `localhost:8000`).

## 4. CLI deploy (optional)

```powershell
cd web
npx vercel login
npx vercel link
npx vercel --prod
```

## 5. Full stack (production)

| Component | Host |
|-----------|------|
| Frontend | **Vercel** (`web/`) |
| FastAPI | Render / Railway / EC2 |
| Postgres + pgvector | Neon / Supabase / RDS |
| Redis | Upstash |
| MinIO / S3 | AWS S3 |
| Ollama | EC2 or local |

See `BUILD_GUIDE.md` and `aws/PHASE1_CHECKLIST.md`.
