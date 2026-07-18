# AWS Phase 1 Checklist (accounts + wiring — not full deploy yet)

Do these in the AWS Console. Region recommendation: **ap-south-1 (Mumbai)**.

## A. Account & CLI

- [ ] AWS account created / billing alert set  
- [ ] IAM user for yourself (not root) with programmatic access for CLI  
- [ ] Run locally: `aws configure` (Access Key, Secret, region `ap-south-1`)  
- [ ] Never put keys in git — only in `.env.local` / EC2 IAM roles later  

## B. Cognito (Auth)

- [ ] Cognito → User pools → Create user pool  
- [ ] Sign-in: email  
- [ ] App client: public client (no secret) for Next.js  
- [ ] Copy into `web/.env.local`:
  - `NEXT_PUBLIC_COGNITO_USER_POOL_ID`
  - `NEXT_PUBLIC_COGNITO_CLIENT_ID`
  - `NEXT_PUBLIC_COGNITO_REGION`
- [ ] Until these are set, app uses **local dev auth bypass**

## C. S3 (create in Phase 2, plan now)

- [ ] Bucket name idea: `spenddna-statements-<yourname>` (globally unique)  
- [ ] Block all public access  
- [ ] Default encryption SSE-S3 or SSE-KMS  
- [ ] CORS for localhost:3000 + Vercel domain (presigned PUT from browser)  

## D. RDS PostgreSQL + pgvector (Phase 2+)

- [ ] Create PostgreSQL 16 instance (hackathon: `db.t4g.micro`)  
- [ ] Private subnet / security group: allow 5432 only from EC2 SG  
- [ ] Enable `pgvector` extension after connect: `CREATE EXTENSION vector;`  
- [ ] Run `docker/init/01_schema.sql` against RDS  
- [ ] Put connection string in server env only (`DATABASE_URL`)  

## E. ElastiCache Redis (Phase 5–6)

- [ ] Redis 7, small node, same VPC as EC2  
- [ ] `REDIS_URL` on FastAPI / Next server only  

## F. SQS (Phase 2+)

- [ ] Queue: `spenddna-parse-jobs`  
- [ ] Dead-letter queue for poison messages  
- [ ] `QUEUE_MODE=aws` + `AWS_SQS_QUEUE_URL` on workers  

## G. EC2 for FastAPI + Ollama (Phase 6 deploy)

- [ ] Ubuntu 22.04+, open 8000 only to Vercel IPs or via private ALB (hackathon: restrict to your IP)  
- [ ] Install Docker or Python venv + Ollama  
- [ ] IAM instance role: S3 read, SQS consume, (optional) SES later  
- [ ] Systemd or Docker Compose for `uvicorn` + Ollama  

## H. Vercel (Phase 6)

- [ ] Import GitHub repo  
- [ ] Root directory: `web`  
- [ ] Set all `NEXT_PUBLIC_*` + server secrets  
- [ ] `AI_BACKEND_URL` = public HTTPS URL of EC2/ALB  

## Security reminders

- Browser never gets `AWS_SECRET`, `DATABASE_URL`, or `AI_BACKEND_INTERNAL_SECRET`  
- Mask PII in FastAPI before Ollama  
- Prefer IAM roles on EC2 over long-lived access keys  
