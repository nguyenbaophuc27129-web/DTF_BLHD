@echo off
rem STEG-SHIELD offline kit - mo 2 cua so server demo (ASCII only cho an toan encoding)
rem Dung: double-click file nay. Backend ~40s (lan dau load model), frontend ~10s.
setlocal
set "ROOT=%~dp0.."

echo [1/2] Backend:  http://127.0.0.1:8000  (chay tu steg-shield\backend - db seed chinh thuc)
start "SS-Backend-8000" /D "%ROOT%\steg-shield\backend" cmd /k python -m uvicorn app.main:app --host 0.0.0.0 --port 8000

echo [2/2] Frontend: http://localhost:3001
start "SS-Frontend-3001" /D "%ROOT%\steg-shield\frontend" cmd /k npm run dev

echo.
echo Dang cho 12 giay roi mo trinh duyet...
timeout /t 12 /nobreak >nul
start "" http://localhost:3001/
echo.
echo Neu trang chua len: doi them 20-30 giay roi F5.
echo Tat demo: dong 2 cua so "SS-Backend-8000" va "SS-Frontend-3001".
endlocal
