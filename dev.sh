#!/bin/bash
# Treepedia Development Startup Script
# Usage: ./dev.sh

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

echo -e "${CYAN}🌳 Treepedia Dev Setup${NC}"
echo "-----------------------------------"

# ── 1. Check Docker ──────────────────────────────────────────────────────────
if command -v docker &>/dev/null; then
  echo -e "${GREEN}✓${NC} Docker found"
  echo -e "${YELLOW}→ Starting PostgreSQL via Docker Compose...${NC}"
  docker compose -f "$SCRIPT_DIR/docker-compose.yml" up -d postgres
  echo -e "${GREEN}✓${NC} PostgreSQL running on port 5433"
else
  echo -e "${YELLOW}⚠ Docker not found — make sure PostgreSQL is running manually on port 5433${NC}"
fi

echo ""

# ── 2. Backend ───────────────────────────────────────────────────────────────
echo -e "${CYAN}▶ Starting FastAPI backend...${NC}"

cd "$SCRIPT_DIR/apps/api"

if [ ! -d "venv" ]; then
  echo "  Creating Python virtual environment (python3.11)..."
  python3.11 -m venv venv
fi

source venv/bin/activate

echo "  Installing Python dependencies..."
pip install -r requirements.txt -q

echo "  Running Alembic migrations..."
alembic upgrade head 2>&1 | tail -3

echo "  Starting uvicorn..."
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!
echo -e "${GREEN}✓${NC} API running at http://localhost:8000 (PID $BACKEND_PID)"

echo ""

# ── 3. Frontend ──────────────────────────────────────────────────────────────
echo -e "${CYAN}▶ Starting Next.js frontend...${NC}"

cd "$SCRIPT_DIR/apps/web"

if [ ! -d "node_modules" ]; then
  echo "  Installing npm packages..."
  npm install -q
fi

echo "  Starting Next.js dev server..."
npm run dev &
FRONTEND_PID=$!
echo -e "${GREEN}✓${NC} Web app running at http://localhost:3000 (PID $FRONTEND_PID)"

echo ""
echo -e "${GREEN}🌳 Treepedia is ready!${NC}"
echo "  → Frontend: http://localhost:3000"
echo "  → API:      http://localhost:8000"
echo "  → API Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop all services."

# Wait for Ctrl+C and kill background processes
trap "echo ''; echo 'Stopping...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit 0" INT TERM
wait
