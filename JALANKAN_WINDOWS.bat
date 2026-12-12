@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    py -3 -m venv .venv
    if errorlevel 1 goto failed
)
".venv\Scripts\python.exe" -c "import fastapi, uvicorn, jinja2, multipart, itsdangerous" >nul 2>&1
if errorlevel 1 (
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 goto failed
)
echo.
echo Website lokal: http://127.0.0.1:8000
echo Akun demo: instance\AKUN_DEMO.txt (dibuat saat server mulai)
echo Hentikan server dengan Ctrl+C.
echo.
".venv\Scripts\python.exe" app.py
pause
exit /b
:failed
echo Gagal menjalankan. Pastikan Python 3 sudah terpasang dan koneksi internet tersedia untuk instalasi paket.
echo Lihat README.md untuk instruksi manual.
pause
exit /b 1
