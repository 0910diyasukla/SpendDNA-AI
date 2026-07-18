import { NextResponse } from "next/server";

import { callAiBackend } from "@/lib/ai-backend";
import { getSessionUser } from "@/lib/auth";
import type { HealthScore, Insight } from "@/types/finance";

export async function GET() {
  const user = await getSessionUser();
  if (!user) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  try {
    const result = await callAiBackend<{
      insights: Insight[];
      health: HealthScore;
    }>("/v1/insights", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ transactions: [] }),
    });
    return NextResponse.json({ user: user.email, ...result });
  } catch (error) {
    const message = error instanceof Error ? error.message : "Insights failed";
    return NextResponse.json({ error: message }, { status: 502 });
  }
}
