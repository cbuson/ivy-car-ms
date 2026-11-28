@echo off
setlocal
cd /d "%~dp0"
title IVY CAR - Aquisicao Agua e Logistica
where py >nul 2>nul
if not errorlevel 1 (
    py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3,8) else 1)" >nul 2>nul
    if not errorlevel 1 set "PY=py -3"
)
if not defined PY (
    python -c "import sys; sys.exit(0 if sys.version_info >= (3,8) else 1)" >nul 2>nul
    if not errorlevel 1 set "PY=python"
)
if not defined PY (
    echo Python 3.8 ou superior nao encontrado.
    pause
    exit /b 1
)
:menu
cls
echo IVY CAR - Somente Mato Grosso do Sul
echo 1 - Baixar pocos SIAGAS com fichas tecnicas (PIH MS)
echo 2 - Baixar somente dados basicos dos pocos
echo 3 - Abrir portal oficial CONAB para obter CSV de MS
echo 4 - Importar CSV SICARM ja baixado
echo 5 - Sair
choice /c 12345 /n /m "Escolha: "
if errorlevel 5 exit /b 0
if errorlevel 4 goto silos
if errorlevel 3 goto portal
if errorlevel 2 goto basico
%PY% scripts\adquirir_agua_logistica.py pocos
goto retorno
:basico
%PY% scripts\adquirir_agua_logistica.py pocos --somente-basico
goto retorno
:portal
%PY% scripts\adquirir_agua_logistica.py portal-conab
goto retorno
:silos
%PY% scripts\adquirir_agua_logistica.py silos
:retorno
pause
goto menu
