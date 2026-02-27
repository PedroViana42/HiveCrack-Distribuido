@echo off
cd /d "%~dp0"
title Iniciar Painel do Mestre
color 0E

echo ==============================================
echo       ABRINDO PAINEL DE CONTROLE...
echo ==============================================
echo.
echo Para essa janela funcionar, voce ja deve ter o REDIS rodando!
echo (ex: docker run -d -p 6379:6379 redis)
echo.

python painel_mestre.py
pause
