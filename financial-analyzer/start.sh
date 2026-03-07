#!/bin/bash
# Financial Analyzer — start both servers with one command

ROOT="$(cd "$(dirname "$0")" && pwd)"

echo ""
echo "  Financial Statement Analyzer"
echo "  ============================="

# Start backend
echo ""
echo "  [1/2] Starting backend on http://localhost:8000 ..."
cd "$ROOT/backend"
source venv/bin/activate
uvicorn main:app --reload --port 8000 &
BACKEND_PID=$!

# Brief pause so backend logs don't overlap with frontend startup
sleep 1

# Start frontend
echo ""
echo "  [2/2] Starting frontend on http://localhost:3000 ..."
cd "$ROOT/frontend"
npm run dev &
FRONTEND_PID=$!

echo ""
echo "  App:      http://localhost:3000"
echo "  API docs: http://localhost:8000/docs"
echo ""
echo "  Press Ctrl+C to stop both servers."
echo ""

# Trap Ctrl+C and kill both processes cleanly
trap "echo ''; echo 'Stopping servers...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit 0" INT TERM

# Wait for both background jobs
wait
