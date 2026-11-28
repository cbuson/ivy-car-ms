@echo off
setlocal
title IVY CAR - Servidor local
cd /d "%~dp0"
where py >nul 2>nul
if not errorlevel 1 (
    py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)" >nul 2>nul
    if not errorlevel 1 goto run_py
)
where python >nul 2>nul
if not errorlevel 1 (
    python -c "import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)" >nul 2>nul
    if not errorlevel 1 goto run_python
)
echo Instale Python 3.8 ou superior e execute novamente.
pause
exit /b 1
:run_py
py -3 "%~dp0scripts\servir.py"
goto finish
:run_python
python "%~dp0scripts\servir.py"
:finish
set "rc=%errorlevel%"
pause
exit /b %rc%
