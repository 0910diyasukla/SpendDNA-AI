-- Local dev user (matches web/lib/auth.ts dev-bypass id)
INSERT INTO users (id, cognito_sub, email, display_name)
VALUES (
  '00000000-0000-4000-8000-000000000001',
  'dev-bypass',
  'dev@spenddna.local',
  'Local Dev User'
)
ON CONFLICT (id) DO NOTHING;
