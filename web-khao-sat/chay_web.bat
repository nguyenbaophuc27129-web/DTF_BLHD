@echo off
rem STEG-SHIELD web-khao-sat - web quang ba + khao sat + dashboard admin (ASCII only)
rem Dung: double-click file nay. Web khac hoan toan voi steg-shield (port 8050).
rem Landing: http://127.0.0.1:8050/  |  Khao sat: /khao-sat.html  |  Admin: /admin.html
setlocal
cd /d "%~dp0"

echo [1/3] Cai dependencies loi (neu chua co)...
python -m pip install -r requirements.txt -q
python -m pip install -r requirements-export.txt -q 2>nul
if errorlevel 1 echo       (Bo qua requirements-export - thieu pyreadstat thi khong xuat .sav, CSV+.sps van chay)

echo [2/3] Khoi dong server port 8050...
start "KS-Web-8050" cmd /k python -m uvicorn backend.main:app --host 0.0.0.0 --port 8050

echo [3/3] Cho 5 giay roi mo trinh duyet...
timeout /t 5 /nobreak >nul
start "" http://127.0.0.1:8050/

echo.
echo ==================================================================
echo  CANH BAO: neu chua tao file .env, server dung tai khoan mac dinh:
echo     admin@stegshield.vn / steg-shield-2026
echo  DOI MAT KHAU TRUOC KHI PHAT THAT (copy .env.example thanh .env roi sua).
echo ==================================================================
echo.
echo Tat web: dong cua so "KS-Web-8050".
echo Neu xoa nham file web_khao_sat.db: restart lai - admin tu seed lai.
endlocal
