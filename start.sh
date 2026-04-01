#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"

echo "==> Building frontend..."
cd "$ROOT/frontend"
pnpm install --frozen-lockfile
VITE_API_BASE_URL="" pnpm build-only

echo "==> Installing backend dependencies..."
cd "$ROOT/backend"
pip install -q -r requirements.txt

echo ""
echo "  PyHH запущен: http://localhost:8000"
echo ""

STATIC_DIR="$ROOT/frontend/dist" \
  uvicorn app.main:application --host 127.0.0.1 --port 8000
