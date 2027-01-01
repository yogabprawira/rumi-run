@echo off
rem Windows: double-click to play. Close this window to stop.
cd /d "%~dp0"
curl -s -o nul http://localhost:8080/ && (start chrome http://localhost:8080/ & exit /b)
start "" /b cmd /c "for /l %%i in (1,1,120) do (curl -s -o nul http://localhost:8080/ && start chrome http://localhost:8080/ && exit || ping -n 2 127.0.0.1 >nul)"
if exist rumi-run.exe (rumi-run.exe) else (blood run server.main)
pause
