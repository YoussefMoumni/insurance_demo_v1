@echo off
setlocal enabledelayedexpansion

echo === Checking prerequisites ===

:: Check Python 3.10+
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Install from https://python.org
    exit /b 1
)
for /f "tokens=2" %%v in ('python --version 2^>^&1') do set PYTHON_VER=%%v
echo OK Python %PYTHON_VER%

:: Check Node.js 18+
node --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Node.js not found. Install from https://nodejs.org
    exit /b 1
)
for /f "tokens=1" %%v in ('node --version') do set NODE_VER=%%v
echo OK Node.js %NODE_VER%

:: Check npm
npm --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: npm not found
    exit /b 1
)
echo OK npm
echo.

:: Database — default to SQLite
if not defined DATABASE_URL set DATABASE_URL=sqlite:///./app.db
echo Database: %DATABASE_URL%

:: Find available ports
set BACKEND_PORT=9000
:find_backend_port
netstat -an | find ":%BACKEND_PORT% " >nul 2>&1
if not errorlevel 1 (
    echo Port %BACKEND_PORT% in use, trying next...
    set /a BACKEND_PORT+=1
    goto find_backend_port
)

set FRONTEND_PORT=5173
:find_frontend_port
netstat -an | find ":%FRONTEND_PORT% " >nul 2>&1
if not errorlevel 1 (
    echo Port %FRONTEND_PORT% in use, trying next...
    set /a FRONTEND_PORT+=1
    goto find_frontend_port
)

:: Backend setup
echo === Setting up backend ===
cd backend
if not exist ".venv" python -m venv .venv
call .venv\Scripts\activate.bat

pip install . -q

:: Seed database
echo Seeding database...
python -m app.seed 2>nul || python app\seed.py 2>nul || echo Seed skipped

echo Starting backend on http://localhost:%BACKEND_PORT%
start /b uvicorn app.main:app --host 0.0.0.0 --port %BACKEND_PORT%
for /f "tokens=2" %%p in ('tasklist /fi "imagename eq python.exe" /fo list ^| find "PID:"') do (
    echo %%p >> ..\pids.txt
    goto backend_started
)
:backend_started
cd ..

:: Frontend setup
echo === Setting up frontend ===
cd frontend
call npm install -q

:: Update .env with backend port
if exist ".env" (
    powershell -Command "(Get-Content .env) -replace 'VITE_API_URL=.*', 'VITE_API_URL=http://localhost:%BACKEND_PORT%' | Set-Content .env"
)

:: Update shared_config.json with ports
if exist "shared_config.json" (
    powershell -Command "$cfg = Get-Content 'shared_config.json' | ConvertFrom-Json; $cfg.ports.backend = %BACKEND_PORT%; $cfg.ports.frontend_web = %FRONTEND_PORT%; $cfg | ConvertTo-Json -Depth 10 | Set-Content 'shared_config.json'"
)

echo Starting frontend on http://localhost:%FRONTEND_PORT%
start /b npm run dev -- --port %FRONTEND_PORT%
cd ..

echo.
echo === Services running ===
echo   Backend:  http://localhost:%BACKEND_PORT%
echo   Frontend: http://localhost:%FRONTEND_PORT%
echo.
echo === Default Credentials ===
echo   Admin:    admin@example.com / admin123
echo   Reviewer: reviewer@example.com / reviewer123
echo   User:     user@example.com / user123
echo.
echo Press Ctrl+C to stop, or run stop.bat
pause
