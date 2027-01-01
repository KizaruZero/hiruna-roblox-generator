@echo off
cd /d "%~dp0"
where py >nul 2>&1
if %errorlevel%==0 (
  py -3 app.py
) else (
  python app.py
)
if errorlevel 1 (
  echo.
  echo Aplikasi gagal dijalankan. Pastikan Python 3.10+ dengan Tkinter terpasang.
  pause
)
