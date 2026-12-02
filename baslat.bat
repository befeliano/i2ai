@echo off
rem pair10_teamCluster - one click start (Windows): creates .venv if needed, installs requirements,
rem starts the local web server and opens the browser. Needs Python 3.9+ and internet access.
setlocal
cd /d "%~dp0"
if "%PORT%"=="" set "PORT=8000"
if not exist ".venv\Scripts\python.exe" (
  echo Sanal ortam kuruluyor...
  py -3 -m venv .venv 2>nul || python -m venv .venv
)
".venv\Scripts\python.exe" -m pip install -q -r supplementary\requirements.txt
echo Ders Secim Asistani: http://127.0.0.1:%PORT%/   (kapatmak icin bu pencerede Ctrl+C)
start "" cmd /c "timeout /t 4 >nul & start http://127.0.0.1:%PORT%/"
cd supplementary
"..\.venv\Scripts\python.exe" -X utf8 -m web.server --port %PORT%
