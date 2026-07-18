"use client";

import { useCallback, useEffect, useState } from "react";
import { Loader2 } from "lucide-react";

import { AiChat } from "@/components/ai-chat";
import { AiInsights } from "@/components/ai-insights";
import { DashboardCharts } from "@/components/dashboard-charts";
import { MaskDemo } from "@/components/mask-demo";
import { PdfUpload } from "@/components/pdf-upload";
import { Badge } from "@/components/ui/badge";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import type { Transaction } from "@/types/finance";

type DashboardData = {
  snapshot: {
    total_spend: number;
    total_income: number;
    transaction_count: number;
    anomaly_count: number;
  };
  category_breakdown: { category: string; amount: number }[];
  monthly_trends: { month: string; spend: number; income: number }[];
  income_vs_expense: { name: string; value: number }[];
  top_merchants: { merchant: string; amount: number }[];
  anomalies: Transaction[];
};

function formatInr(value: number) {
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  }).format(value);
}

export function DashboardShell() {
  const [loading, setLoading] = useState(true);
  const [refreshKey, setRefreshKey] = useState(0);
  const [data, setData] = useState<DashboardData | null>(null);

  const loadDashboard = useCallback(async () => {
    setLoading(true);
    try {
      const res = await fetch("/api/dashboard");
      const json = await res.json();
      if (res.ok) setData(json);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadDashboard();
  }, [loadDashboard, refreshKey]);

  function handleUploaded() {
    setRefreshKey((k) => k + 1);
  }

  const snapshot = data?.snapshot;

  return (
    <div className="mx-auto flex max-w-6xl flex-col gap-8 px-6 py-10">
      <div className="space-y-2">
        <Badge>Runnable</Badge>
        <h1 className="text-3xl font-semibold tracking-tight">Dashboard</h1>
        <p className="max-w-2xl text-muted-foreground">
          Upload → mask → categorize → chart → insights → RAG chat. PII is
          redacted before any Ollama or embedding call.
        </p>
      </div>

      <PdfUpload onUploaded={handleUploaded} />

      {loading && !data ? (
        <div className="flex items-center gap-2 text-muted-foreground">
          <Loader2 className="size-4 animate-spin" />
          Loading dashboard…
        </div>
      ) : null}

      <div className="grid gap-4 md:grid-cols-3">
        <Card>
          <CardHeader>
            <CardDescription>Total spend</CardDescription>
            <CardTitle>{snapshot ? formatInr(snapshot.total_spend) : "—"}</CardTitle>
          </CardHeader>
        </Card>
        <Card>
          <CardHeader>
            <CardDescription>Income</CardDescription>
            <CardTitle>{snapshot ? formatInr(snapshot.total_income) : "—"}</CardTitle>
          </CardHeader>
        </Card>
        <Card>
          <CardHeader>
            <CardDescription>Health / anomalies</CardDescription>
            <CardTitle>
              {snapshot
                ? `${snapshot.transaction_count} txns · ${snapshot.anomaly_count} unusual`
                : "—"}
            </CardTitle>
          </CardHeader>
        </Card>
      </div>

      {data ? (
        <DashboardCharts
          categoryBreakdown={data.category_breakdown}
          monthlyTrends={data.monthly_trends}
          incomeVsExpense={data.income_vs_expense}
          topMerchants={data.top_merchants}
        />
      ) : null}

      <div className="grid gap-4 lg:grid-cols-2">
        <MaskDemo />
        <AiInsights refreshKey={refreshKey} />
      </div>

      <AiChat />

      {data && data.anomalies.length > 0 ? (
        <Card>
          <CardHeader>
            <CardTitle>Unusual transactions</CardTitle>
            <CardDescription>Large or duplicate spends detected</CardDescription>
          </CardHeader>
          <CardContent className="space-y-2 text-sm">
            {data.anomalies.map((txn, i) => (
              <div key={i} className="rounded border border-border p-3">
                <p>{txn.description_masked ?? txn.description}</p>
                <p className="text-muted-foreground">
                  {formatInr(Math.abs(txn.amount))} ·{" "}
                  {(txn.anomaly_reasons as string[] | undefined)?.join(", ")}
                </p>
              </div>
            ))}
          </CardContent>
        </Card>
      ) : null}
    </div>
  );
}
