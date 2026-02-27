@echo off
cd /d "%~dp0"
title Iniciar PC como Escravo (Worker)
color 0A

echo ==============================================
echo       INICIALIZANDO COMO ROBO (WORKER)
echo ==============================================
echo.
echo Aguardando tarefas do Servidor Mestre...
echo Para cancelar e sair, aperte CTRL+C
echo.

:: O comando do Celery para Windows mudou. Ele usa o "-P solo" para evitar um bug famoso no Windows
celery -A celery_worker worker --loglevel=info -P solo

pause
