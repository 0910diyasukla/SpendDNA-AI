import { NextResponse } from "next/server";

import { callAiBackendForm } from "@/lib/ai-backend";
import { getSessionUser } from "@/lib/auth";
import { getServerEnv } from "@/lib/env";
import type { Transaction } from "@/types/finance";

type UploadResult = {
  ok: boolean;
  error?: string;
  file_name?: string;
  bytes?: number;
  transaction_count?: number;
  transactions?: Transaction[];
};

export async function POST(request: Request) {
  const user = await getSessionUser(request.headers.get("authorization"));
  if (!user) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  const formData = await request.formData();
  const file = formData.get("file");
  if (!file || !(file instanceof File)) {
    return NextResponse.json({ error: "Missing PDF file" }, { status: 400 });
  }

  const env = getServerEnv();
  if (file.size > env.MAX_UPLOAD_BYTES) {
    return NextResponse.json(
      { error: "File exceeds 20MB limit" },
      { status: 400 },
    );
  }

  const isPdf =
    file.type === "application/pdf" ||
    file.type === "application/octet-stream" ||
    file.name.toLowerCase().endsWith(".pdf");
  if (!isPdf) {
    return NextResponse.json({ error: "Only PDF files are accepted" }, { status: 400 });
  }

  const backendForm = new FormData();
  backendForm.append("file", file, file.name);

  try {
    const result = await callAiBackendForm<UploadResult>(
      "/v1/parse/upload-test",
      backendForm,
    );

    if (!result.ok) {
      return NextResponse.json(
        { error: result.error ?? "Upload failed" },
        { status: 400 },
      );
    }

    return NextResponse.json({ user: user.email, ...result });
  } catch (error) {
    const message =
      error instanceof Error ? error.message : "AI backend unreachable";
    return NextResponse.json({ error: message }, { status: 502 });
  }
}
