@echo off
setlocal
cd /d "%~dp0"
title IVY CAR - Silos de Mato Grosso do Sul
where python >nul 2>nul
if errorlevel 1 goto try_py
python -c "import sys; sys.exit(0 if sys.version_info >= (3,8) else 1)" >nul 2>nul
if not errorlevel 1 goto run_python
:try_py
where py >nul 2>nul
if errorlevel 1 goto no_python
py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3,8) else 1)" >nul 2>nul
if not errorlevel 1 goto run_py
:no_python
echo Python 3.8 ou superior nao encontrado.
pause
exit /b 1
:run_python
set "PY=python"
goto confirm
:run_py
set "PY=py -3"
:confirm
echo Baixar o arquivo CONAB/WRI de 2026, verificar o SHA-256 e incorporar apenas MS.
echo Se necessario, instalar o leitor PyArrow e dependencias fora do repositorio Git.
choice /c SN /n /m "Autorizar? [S/N] "
if errorlevel 2 exit /b 0
%PY% scripts\baixar_silos_wri.py --instalar-dependencias
set "rc=%errorlevel%"
if "%rc%"=="0" echo Abra IVY CAR e recarregue a pagina. Camadas - Logistica.
pause
exit /b %rc%
