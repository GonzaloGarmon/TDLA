@echo off
chcp 65001 > nul
title Simulador de Control de CPU (DVFS) - UTN FRBA (Catedra Civale)
mode con: cols=98 lines=36
color 0A

cd /d "%~dp0"

echo =========================================================================================
echo   UNIVERSIDAD TECNOLOGICA NACIONAL - FACULTAD REGIONAL BUENOS AIRES
echo   TEORIA DE CONTROL / TECNOLOGIAS PARA LA AUTOMATIZACION (K4521)
echo   Prof. Omar Oscar Civale
echo   Proyecto: Control de Lazo Cerrado para CPU (DVFS)
echo =========================================================================================
echo.
echo   Iniciando simulacion interactiva en CMD...
echo.

python simulacion.py

echo.
echo Presione cualquier tecla para salir...
pause > nul
