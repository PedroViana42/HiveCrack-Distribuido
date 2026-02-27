@echo off
:: Verifica se esta rodando como Administrador
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo [ERRO] Voce precisa rodar este arquivo como ADMINISTRADOR!
    echo Clique com o botao direito nele e va em "Executar como Administrador".
    pause
    exit /b
)

title Configurar Rede para Amigos
color 0A
echo ===========================================
echo LIBERANDO ACESSO DO MEMURAI E FIREWALL
echo ===========================================
echo.
echo 1) Reiniciando e configurando Servidor Memurai (Protected Mode OFF)...
net stop memurai
powershell -Command "(Get-Content 'C:\Program Files\Memurai\memurai.conf') -replace '^#?bind 127.0.0.1', '#bind 127.0.0.1' -replace '^protected-mode yes', 'protected-mode no' | Set-Content 'C:\Program Files\Memurai\memurai.conf'"
net start memurai
echo.
echo 2) Liberando Porta 6379 no Firewall do Windows (Super Permissao)...
netsh advfirewall firewall delete rule name="Memurai Redis (6379)" >nul 2>&1
netsh advfirewall firewall add rule name="Memurai Redis (6379)" dir=in action=allow protocol=TCP localport=6379 profile=any edge=yes >nul

echo.
echo FEITO! O seu banco agora esta de portas abertas para a Radmin VPN.
echo Mande o arquivo "celery_worker_AMIGO.py" para ele!
pause
