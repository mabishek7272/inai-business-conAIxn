# INAI — Start all services (Windows PowerShell)

Write-Host "=== INAI — Build Connection ===" -ForegroundColor Yellow
Write-Host ""

# 1. Start backend (Docker Compose)
Write-Host "[1/2] Starting backend (Docker Compose)..." -ForegroundColor Cyan
docker compose up -d --build
Write-Host "    API:    http://localhost:8000" -ForegroundColor Green
Write-Host "    Health: http://localhost:8000/health" -ForegroundColor Green
Write-Host "    AI:     OpenRouter — Gemini 2.0 Flash" -ForegroundColor Green
Write-Host ""

# 2. Start Expo mobile
Write-Host "[2/2] Starting Expo (Android)..." -ForegroundColor Cyan
Set-Location mobile
npx expo start --android
