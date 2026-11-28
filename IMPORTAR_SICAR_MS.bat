@echo off
setlocal
cd /d "%~dp0"
set "PYTHON=python"
where py >nul 2>nul && set "PYTHON=py -3"
%PYTHON% -c "import fiona, shapely, pyproj; from shapely.validation import make_valid" >nul 2>nul
if errorlevel 1 (
 echo O importador precisa de Fiona, Shapely e PyProj.
 echo A instalacao ocorre no ambiente local do Python.
 choice /C SN /M "Instalar dependencias agora"
 if errorlevel 2 goto finish
 %PYTHON% -m pip install "fiona>=1.9,<2" "shapely>=2,<3" "pyproj>=3.5,<4"
 if errorlevel 1 goto finish
)
%PYTHON% scripts\importar_sicar_ms.py
:finish
pause
