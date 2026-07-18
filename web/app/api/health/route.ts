import { NextResponse } from "next/server";

import { callAiBackend } from "@/lib/ai-backend";
import { getPublicEnv, isCognitoConfigured } from "@/lib/env";

export async function GET() {
  const publicEnv = getPublicEnv();
  let ai: { status?: string; env?: string } | null = null;
  let aiError: string | null = null;

  try {
    ai = await callAiBackend<{ status: string; env: string }>("/health");
  } catch (error) {
    aiError = error instanceof Error ? error.message : "AI backend unreachable";
  }

  return NextResponse.json({
    ok: true,
    service: "spenddna-web",
    appUrl: publicEnv.NEXT_PUBLIC_APP_URL,
    cognitoConfigured: isCognitoConfigured(),
    aiBackend: ai
      ? { reachable: true, ...ai }
      : { reachable: false, error: aiError },
  });
}
