#!/bin/bash
# INAI — Start all services

set -e

echo "=== INAI — Build Connection ==="
echo ""

# 1. Start backend (Docker Compose)
echo "[1/3] Starting backend services (Docker Compose)..."
docker compose up -d --build
echo "    API:      http://localhost:8000"
echo "    Health:   http://localhost:8000/health"
echo ""

# 2. Ensure Ollama is running locally with Mistral
echo "[2/3] Checking Ollama (local)..."
if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "    Starting Ollama..."
    ollama serve &
    sleep 3
fi
if ! ollama list | grep -q "mistral"; then
    echo "    Pulling mistral model (this may take a few minutes)..."
    ollama pull mistral
fi
echo "    Ollama: http://localhost:11434 ✓"
echo ""

# 3. Start Expo (mobile)
echo "[3/3] Starting Expo mobile app..."
cd mobile
npx expo start --android
