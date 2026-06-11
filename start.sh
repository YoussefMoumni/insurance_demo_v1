#!/bin/bash
# start.sh — Start the full-stack application
set -e
trap 'echo "Shutting down..."; [ -f .pids ] && while IFS= read -r pid; do kill "$pid" 2>/dev/null || true; done < .pids; rm -f .pids; exit 0' SIGINT SIGTERM

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

# Portable sed (macOS + Linux)
portable_sed() {
    if [[ "$OSTYPE" == "darwin"* ]]; then
        sed -i '' "$@"
    else
        sed -i "$@"
    fi
}

# Port detection
find_available_port() {
    local port=$1
    while lsof -iTCP:$port -sTCP:LISTEN -t >/dev/null 2>&1; do
        echo "Port $port in use, trying $((port+1))..." >&2
        port=$((port+1))
    done
    echo $port
}

# === Prerequisite checks ===
check_prerequisites() {
    local errors=0
    echo "=== Checking prerequisites ==="

    if command -v python3 &>/dev/null; then
        PYTHON_VERSION=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
        PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
        PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)
        if [ "$PYTHON_MAJOR" -lt 3 ] || ([ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 10 ]); then
            echo "❌ Python 3.10+ required (found $PYTHON_VERSION)"
            errors=$((errors+1))
        else
            echo "✓ Python $PYTHON_VERSION"
        fi
    else
        echo "❌ Python 3 not found. Install from https://python.org"
        errors=$((errors+1))
    fi

    if command -v node &>/dev/null; then
        NODE_VERSION=$(node --version | sed 's/v//')
        NODE_MAJOR=$(echo $NODE_VERSION | cut -d. -f1)
        if [ "$NODE_MAJOR" -lt 18 ]; then
            echo "❌ Node.js 18+ required (found $NODE_VERSION)"
            errors=$((errors+1))
        else
            echo "✓ Node.js $NODE_VERSION"
        fi
    else
        echo "❌ Node.js not found. Install from https://nodejs.org"
        errors=$((errors+1))
    fi

    if ! command -v npm &>/dev/null; then
        echo "❌ npm not found"
        errors=$((errors+1))
    else
        echo "✓ npm $(npm --version)"
    fi

    if [ $errors -gt 0 ]; then
        echo ""
        echo "❌ $errors prerequisite(s) missing. Please install them and retry."
        exit 1
    fi
    echo ""
}

check_prerequisites

# Backend
echo "=== Setting up backend ==="
cd backend
if [ ! -d ".venv" ]; then
    python3 -m venv .venv
fi
source .venv/bin/activate
pip install . -q

# Database — default to SQLite, override with DATABASE_URL env var
export DATABASE_URL="${DATABASE_URL:-sqlite:///./app.db}"
echo "  Database: $DATABASE_URL"

# Run seed data
echo "Seeding database..."
python3 -m app.seed 2>/dev/null || python3 app/seed.py 2>/dev/null || true

BACKEND_PORT=$(find_available_port 9000)
echo "Starting backend on http://localhost:$BACKEND_PORT"
uvicorn app.main:app --host 0.0.0.0 --port $BACKEND_PORT &
BACKEND_PID=$!
cd "$SCRIPT_DIR"

# Frontend
echo "=== Setting up frontend ==="
cd frontend
npm install -q

FRONTEND_PORT=$(find_available_port 5173)

# Update frontend API URL to point to backend
if [ -f ".env" ]; then
    portable_sed "s|VITE_API_URL=.*|VITE_API_URL=http://localhost:$BACKEND_PORT|" .env
fi

# Update shared_config.json with ports using Python (portable)
if [ -f "shared_config.json" ]; then
    python3 -c "
import json, sys
with open('shared_config.json') as f: cfg = json.load(f)
cfg['ports']['backend'] = int(sys.argv[1])
cfg['ports']['frontend_web'] = int(sys.argv[2])
with open('shared_config.json', 'w') as f: json.dump(cfg, f, indent=2)
" "$BACKEND_PORT" "$FRONTEND_PORT" 2>/dev/null || true
fi

# Update CORS in backend .env
if [ -f "../backend/.env" ]; then
    portable_sed "s|CORS_ORIGINS=.*|CORS_ORIGINS=http://localhost:$FRONTEND_PORT|" ../backend/.env 2>/dev/null || true
fi

echo "Starting frontend on http://localhost:$FRONTEND_PORT"
npm run dev -- --port $FRONTEND_PORT &
FE_PID=$!
cd "$SCRIPT_DIR"

# Save PIDs
echo "$BACKEND_PID" > .pids
echo "$FE_PID" >> .pids

echo ""
echo "=== Services running ==="
echo "  Backend:  http://localhost:$BACKEND_PORT"
echo "  Frontend: http://localhost:$FRONTEND_PORT"
echo ""
echo "=== Default Credentials ==="
echo "  Admin:    admin@example.com / admin123"
echo "  Reviewer: reviewer@example.com / reviewer123"
echo "  User:     user@example.com / user123"
echo ""
echo "Press Ctrl+C to stop all services"
wait
