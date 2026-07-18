import { NextResponse } from "next/server";

import { callAiBackend } from "@/lib/ai-backend";
import { getSessionUser } from "@/lib/auth";

export async function POST(request: Request) {
  const user = await getSessionUser(request.headers.get("authorization"));
  if (!user) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  const body = (await request.json()) as { question?: string };
  if (!body.question?.trim()) {
    return NextResponse.json({ error: "Question is required" }, { status: 400 });
  }

  try {
    const result = await callAiBackend<{
      answer: string;
      question: string;
      citations: string[];
      mode: string;
    }>("/v1/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question: body.question.trim() }),
    });
    return NextResponse.json({ user: user.email, ...result });
  } catch (error) {
    const message = error instanceof Error ? error.message : "Chat failed";
    return NextResponse.json({ error: message }, { status: 502 });
  }
}
