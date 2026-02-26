#!/bin/bash
# ─── InstaTrack Startup Script ───────────────────────────────────────────────
# Run this with: ./start.sh

cd "$(dirname "$0")"

echo "🚀 Starting InstaTrack..."
echo ""

# Activate virtual environment
source venv/bin/activate

# Kill any existing processes
pkill -f uvicorn 2>/dev/null
pkill -f ngrok 2>/dev/null
sleep 1

# Start ngrok in background (uses your static domain if configured, otherwise dynamic)
echo "🌐 Starting ngrok tunnel..."
ngrok http 8000 --domain=matilda-improbable-betsey.ngrok-free.dev &
sleep 3

# Start the server (.env is auto-loaded by the app)
echo "⚡ Starting FastAPI server..."
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  📊 Dashboard:  http://localhost:8000"
echo "  🔑 Gemini AI:  Loaded from .env"
echo "  📗 Sheet ID:   Loaded from .env"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
