@echo off
echo Stopping services...
if exist pids.txt (
    for /f %%p in (pids.txt) do (
        taskkill /PID %%p /F >nul 2>&1
        echo Stopped PID %%p
    )
    del pids.txt
    echo All services stopped
) else (
    echo No pids.txt found — services may not be running
)
