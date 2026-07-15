@echo off
title Servidor de Inventario - INAMHI
echo Iniciando el sistema de inventarios y tunel de conexion...

:: Inicia el servidor de la aplicación en una ventana nueva
start "Servidor Inventario" ".venv\Scripts\python.exe" app.py

:: Inicia el tunel de ngrok en otra ventana nueva
:: Asume que ngrok.exe esta en la misma carpeta que este archivo .bat
start "Tunel Ngrok" ngrok http 5050

echo.
echo ==========================================================
echo PROCESO INICIADO
echo 1. Se ha abierto la ventana del servidor.
echo 2. Se ha abierto la ventana de ngrok.
echo Busca en la ventana de "Tunel Ngrok" el link de "Forwarding".
echo NO cierres ninguna de las ventanas.
echo ==========================================================
pause