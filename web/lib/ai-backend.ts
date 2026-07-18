import { getServerEnv } from "@/lib/env";

export async function callAiBackend<T>(
  path: string,
  init?: RequestInit,
): Promise<T> {
  const env = getServerEnv();
  const url = `${env.AI_BACKEND_URL.replace(/\/$/, "")}${path}`;

  const res = await fetch(url, {
    ...init,
    headers: {
      "X-Internal-Secret": env.AI_BACKEND_INTERNAL_SECRET,
      ...(init?.headers || {}),
    },
    cache: "no-store",
  });

  if (!res.ok) {
    const text = await res.text();
    throw new Error(`AI backend ${res.status}: ${text}`);
  }

  return res.json() as Promise<T>;
}

export async function callAiBackendForm<T>(
  path: string,
  formData: FormData,
): Promise<T> {
  const env = getServerEnv();
  const url = `${env.AI_BACKEND_URL.replace(/\/$/, "")}${path}`;

  const res = await fetch(url, {
    method: "POST",
    headers: {
      "X-Internal-Secret": env.AI_BACKEND_INTERNAL_SECRET,
    },
    body: formData,
    cache: "no-store",
  });

  if (!res.ok) {
    const text = await res.text();
    throw new Error(`AI backend ${res.status}: ${text}`);
  }

  return res.json() as Promise<T>;
}
