import { isCognitoConfigured } from "@/lib/env";

export type SessionUser = {
  id: string;
  email: string;
  name: string;
  mode: "cognito" | "dev-bypass";
};

/**
 * Phase 1: local bypass when Cognito env vars are empty.
 * Phase 1→prod: verify Cognito JWT from Authorization header / cookie.
 */
export async function getSessionUser(
  _authorizationHeader?: string | null,
): Promise<SessionUser | null> {
  if (!isCognitoConfigured()) {
    return {
      id: "00000000-0000-4000-8000-000000000001",
      email: "dev@spenddna.local",
      name: "Local Dev User",
      mode: "dev-bypass",
    };
  }

  // TODO(Phase 1 Cognito): verify JWT against Cognito JWKS and map sub → user
  return null;
}
