import Link from "next/link";
import { ArrowRight, Lock, Sparkles, Upload } from "lucide-react";

import { PdfUpload } from "@/components/pdf-upload";
import { Badge } from "@/components/ui/badge";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

export default function HomePage() {
  return (
    <div className="mx-auto flex max-w-5xl flex-col gap-10 px-6 py-16">
      <section className="space-y-5">
        <Badge variant="outline">Architecture locked · Phase 1 foundation</Badge>
        <h1 className="max-w-3xl text-4xl font-semibold tracking-tight md:text-5xl">
          SpendDNA AI
        </h1>
        <p className="max-w-2xl text-lg text-muted-foreground">
          Upload any bank statement PDF (up to 20MB), extract and categorize
          transactions, generate AI insights, detect anomalies, and chat with
          your financial data — with privacy masking before any model sees it.
        </p>
        <div className="flex flex-wrap gap-3">
          <Link
            href="/dashboard"
            className="inline-flex items-center gap-2 rounded-lg bg-primary px-4 py-2 text-sm font-medium text-primary-foreground"
          >
            Open dashboard
            <ArrowRight className="size-4" />
          </Link>
          <Link
            href="/api/health"
            className="inline-flex items-center gap-2 rounded-lg border border-border px-4 py-2 text-sm font-medium"
          >
            Check system health
          </Link>
        </div>
      </section>

      <PdfUpload />

      <section className="grid gap-4 md:grid-cols-3">
        <Card>
          <CardHeader>
            <Upload className="mb-2 size-5" />
            <CardTitle>Upload → S3 → Queue</CardTitle>
            <CardDescription>
              Next.js Route Handlers authenticate, store metadata, and enqueue
              parse jobs. Browser never holds AWS secrets.
            </CardDescription>
          </CardHeader>
        </Card>
        <Card>
          <CardHeader>
            <Lock className="mb-2 size-5" />
            <CardTitle>Mask before AI</CardTitle>
            <CardDescription>
              Account numbers, UPI, PAN, cards, and phones are redacted in
              FastAPI before Ollama or embeddings run.
            </CardDescription>
          </CardHeader>
        </Card>
        <Card>
          <CardHeader>
            <Sparkles className="mb-2 size-5" />
            <CardTitle>RAG chat + insights</CardTitle>
            <CardDescription>
              pgvector retrieval + Qwen via Ollama. Dashboard charts with
              Recharts in later phases.
            </CardDescription>
          </CardHeader>
        </Card>
      </section>

      <Card>
        <CardHeader>
          <CardTitle>What to do next</CardTitle>
          <CardDescription>
            Follow <code className="text-xs">BUILD_GUIDE.md</code> — local first,
            then AWS.
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-2 text-sm text-muted-foreground">
          <p>1. Start Docker Compose (Postgres + Redis + MinIO).</p>
          <p>2. Run FastAPI on :8000 and Next.js on :3000.</p>
          <p>3. Install Ollama and pull Qwen when you reach Phase 5.</p>
          <p>4. Create Cognito / RDS / S3 / SQS only when promoting to AWS.</p>
        </CardContent>
      </Card>
    </div>
  );
}
