@echo off
chcp 65001 > nul
title Simulador de Control de CPU (DVFS) - UTN FRBA (Catedra Civale)
mode con: cols=98 lines=36
color 0A

cd /d "%~dp0"

echo =========================================================================================
echo   UNIVERSIDAD TECNOLOGICA NACIONAL - FACULTAD REGIONAL BUENOS AIRES
echo   TEORIA DE CONTROL / TECNOLOGIAS DE LA AUTOMATIZACION (K-4521) - Catedra Civale
echo   Proyecto: Control de Lazo Cerrado para CPU (DVFS)
echo =========================================================================================
echo.
echo   Seleccione el modo de ejecucion:
echo     [1] Aplicativo interactivo de escritorio en tiempo real (Tkinter - app.py)
echo     [2] Simulador en consola CLI 300s (simulacion.py)
echo.
set /p opcion="Ingrese 1 o 2 (por defecto 1): "

if "%opcion%"=="2" (
    python simulacion.py
) else (
    python app.py
)

echo.
echo Presione cualquier tecla para salir...
pause > nul
