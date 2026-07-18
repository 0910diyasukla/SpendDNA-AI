import { z } from "zod";

const serverSchema = z.object({
  AI_BACKEND_URL: z.string().url().default("http://localhost:8000"),
  AI_BACKEND_INTERNAL_SECRET: z.string().min(1),
  DATABASE_URL: z.string().optional(),
  REDIS_URL: z.string().optional(),
  S3_ENDPOINT_URL: z.string().optional(),
  S3_REGION: z.string().default("ap-south-1"),
  S3_BUCKET: z.string().default("spenddna-statements"),
  S3_ACCESS_KEY_ID: z.string().optional(),
  S3_SECRET_ACCESS_KEY: z.string().optional(),
  S3_FORCE_PATH_STYLE: z
    .string()
    .optional()
    .transform((v) => v === "true"),
  MAX_UPLOAD_BYTES: z.coerce.number().default(20 * 1024 * 1024),
});

const publicSchema = z.object({
  NEXT_PUBLIC_APP_URL: z.string().url().default("http://localhost:3000"),
  NEXT_PUBLIC_COGNITO_USER_POOL_ID: z.string().optional(),
  NEXT_PUBLIC_COGNITO_CLIENT_ID: z.string().optional(),
  NEXT_PUBLIC_COGNITO_REGION: z.string().default("ap-south-1"),
});

export function getServerEnv() {
  return serverSchema.parse({
    AI_BACKEND_URL: process.env.AI_BACKEND_URL,
    AI_BACKEND_INTERNAL_SECRET: process.env.AI_BACKEND_INTERNAL_SECRET,
    DATABASE_URL: process.env.DATABASE_URL,
    REDIS_URL: process.env.REDIS_URL,
    S3_ENDPOINT_URL: process.env.S3_ENDPOINT_URL,
    S3_REGION: process.env.S3_REGION,
    S3_BUCKET: process.env.S3_BUCKET,
    S3_ACCESS_KEY_ID: process.env.S3_ACCESS_KEY_ID,
    S3_SECRET_ACCESS_KEY: process.env.S3_SECRET_ACCESS_KEY,
    S3_FORCE_PATH_STYLE: process.env.S3_FORCE_PATH_STYLE,
    MAX_UPLOAD_BYTES: process.env.MAX_UPLOAD_BYTES,
  });
}

export function getPublicEnv() {
  return publicSchema.parse({
    NEXT_PUBLIC_APP_URL: process.env.NEXT_PUBLIC_APP_URL,
    NEXT_PUBLIC_COGNITO_USER_POOL_ID:
      process.env.NEXT_PUBLIC_COGNITO_USER_POOL_ID,
    NEXT_PUBLIC_COGNITO_CLIENT_ID: process.env.NEXT_PUBLIC_COGNITO_CLIENT_ID,
    NEXT_PUBLIC_COGNITO_REGION: process.env.NEXT_PUBLIC_COGNITO_REGION,
  });
}

export function isCognitoConfigured() {
  const env = getPublicEnv();
  return Boolean(
    env.NEXT_PUBLIC_COGNITO_USER_POOL_ID && env.NEXT_PUBLIC_COGNITO_CLIENT_ID,
  );
}
