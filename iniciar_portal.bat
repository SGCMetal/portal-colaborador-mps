@echo off
cd /d "%~dp0"
echo Iniciando Portal del Colaborador MPS...
echo.
echo Abre en esta computadora: http://localhost:8000
echo Para celular usa la IP de esta computadora, por ejemplo: http://192.168.1.25:8000
echo.
echo Los mensajes del Buzon se guardaran en: data\buzon_colaborador.csv
echo.
python servidor_portal.py
pause
