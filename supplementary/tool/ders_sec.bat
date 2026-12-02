@echo off
rem Ders secim araci (Windows). Uses the repo virtual environment ..\.venv.
rem Usage: ders_sec.bat            (questions)
rem        ders_sec.bat --profile ornek.json --hedef 2
chcp 65001 >nul
cd /d "%~dp0.."
if exist "..\.venv\Scripts\python.exe" (
    "..\.venv\Scripts\python.exe" -m tool.ders_sec %*
) else (
    echo .venv bulunamadi; sistem python kullaniliyor (requests + beautifulsoup4 gerekir^).
    python -m tool.ders_sec %*
)
exit /b %errorlevel%
