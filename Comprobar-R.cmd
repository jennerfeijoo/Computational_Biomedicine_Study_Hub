@echo off
setlocal
pushd "%~dp0" || exit /b 1
set "EXERCISES=%~1"
if not defined EXERCISES set "EXERCISES=D:\MSC_COMPUTATIONAL_BIOMEDICINE\CURSOS\Biostatistics R I\EXERCISES"
if exist "%CD%\.Rlib\" set "R_LIBS=%CD%\.Rlib;%R_LIBS%"
where Rscript.exe >nul 2>nul
if errorlevel 1 (
  echo Rscript no esta en PATH. Consulta GUIA_WINDOWS.md.
  set "RESULT=1"
  goto finish
)
Rscript.exe --vanilla tools\check_bmb830.R "%EXERCISES%"
set "RESULT=%ERRORLEVEL%"
:finish
popd
if /I not "%~2"=="--check" pause
exit /b %RESULT%
