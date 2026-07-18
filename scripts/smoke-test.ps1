# Quick Phase 1 smoke test (run while API + web are up)
$ErrorActionPreference = "Stop"

Write-Host "→ FastAPI /health"
Invoke-RestMethod http://localhost:8000/health | ConvertTo-Json

Write-Host "→ Next /api/health"
Invoke-RestMethod http://localhost:3000/api/health | ConvertTo-Json

Write-Host "→ Mask + categorize via Next BFF"
$body = @{ description = "UPI to john@oksbi Swiggy 987654321012"; amount = -550 } | ConvertTo-Json
Invoke-RestMethod -Method POST -Uri http://localhost:3000/api/mask-categorize -ContentType "application/json" -Body $body | ConvertTo-Json

Write-Host "Smoke test complete."
