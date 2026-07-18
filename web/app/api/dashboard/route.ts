import { NextResponse } from "next/server";

import { callAiBackend } from "@/lib/ai-backend";
import { getSessionUser } from "@/lib/auth";
import type { Transaction } from "@/types/finance";

type DashboardResponse = {
  ok: boolean;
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
  transactions: Transaction[];
};

export async function GET() {
  const user = await getSessionUser();
  if (!user) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  try {
    const result = await callAiBackend<DashboardResponse>("/v1/dashboard");
    return NextResponse.json({ user: user.email, ...result });
  } catch (error) {
    const message = error instanceof Error ? error.message : "Dashboard failed";
    return NextResponse.json({ error: message }, { status: 502 });
  }
}
