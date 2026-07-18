import { NextResponse } from "next/server";
import { z } from "zod";

import { callAiBackend } from "@/lib/ai-backend";
import { getSessionUser } from "@/lib/auth";

const bodySchema = z.object({
  description: z.string().min(1),
  amount: z.number().optional().default(0),
});

export async function POST(request: Request) {
  const user = await getSessionUser(request.headers.get("authorization"));
  if (!user) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  const json = await request.json();
  const parsed = bodySchema.safeParse(json);
  if (!parsed.success) {
    return NextResponse.json({ error: parsed.error.flatten() }, { status: 400 });
  }

  const result = await callAiBackend<{
    description_raw?: string;
    description_masked: string;
    category: string;
    subcategory: string;
    method: string;
  }>("/v1/mask-and-categorize", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(parsed.data),
  });

  return NextResponse.json({ user: user.email, ...result });
}
