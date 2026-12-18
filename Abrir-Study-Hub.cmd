@echo off
setlocal
pushd "%~dp0" || exit /b 1
set "PYTHONUTF8=1"
set "PYTHONPATH=%CD%\src"
set "PY=.venv\Scripts\python.exe"
if exist "%PY%" goto dependencies

echo Preparando Study Hub para Windows...
py -3.12 -m venv .venv 2>nul
if not errorlevel 1 goto dependencies
py -3.11 -m venv .venv 2>nul
if not errorlevel 1 goto dependencies
python -c "import sys; sys.exit(sys.version_info[:2] not in [(3,11),(3,12)])" 2>nul
if errorlevel 1 goto python_missing
python -m venv .venv
if errorlevel 1 goto failed

:dependencies
"%PY%" -c "from PySide6.QtWidgets import QApplication; from computational_biomedicine_study_hub.application import main" 2>nul
if not errorlevel 1 goto ready
echo Instalando dependencias. La primera instalacion requiere Internet.
"%PY%" -m pip install --disable-pip-version-check -e .
if errorlevel 1 goto failed

:ready
if /I "%~1"=="--check" goto check
"%PY%" -m computational_biomedicine_study_hub.application
if errorlevel 1 goto failed
goto done

:check
"%PY%" -m pip check
if errorlevel 1 goto failed
"%PY%" -c "from computational_biomedicine_study_hub.application import MainWindow; from computational_biomedicine_study_hub.content.bmb830.exam_2026 import EXAM_QUESTIONS; assert len(EXAM_QUESTIONS)==12; print('Study Hub OK')"
if errorlevel 1 goto failed
:done
popd
exit /b 0

:python_missing
echo Instala Python 3.12 o 3.11 de 64 bits con el lanzador py.
:failed
echo Consulta GUIA_WINDOWS.md en esta carpeta.
popd
if /I not "%~1"=="--check" pause
exit /b 1
