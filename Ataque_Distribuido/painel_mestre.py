import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
import subprocess
import threading
import redis
import os
from dotenv import load_dotenv

load_dotenv()

def check_redis_connection():
    try:
        redis_host = os.getenv('REDIS_HOST', 'localhost')
        redis_port = int(os.getenv('REDIS_PORT', 6379))
        redis_password = os.getenv('REDIS_PASSWORD', '')
        r = redis.Redis(host=redis_host, port=redis_port, password=redis_password, db=0)
        r.ping()
        return True
    except redis.ConnectionError:
        return False

def clear_redis():
    try:
        redis_host = os.getenv('REDIS_HOST', 'localhost')
        redis_port = int(os.getenv('REDIS_PORT', 6379))
        redis_password = os.getenv('REDIS_PASSWORD', '')
        r1 = redis.Redis(host=redis_host, port=redis_port, password=redis_password, db=0)
        r1.flushdb()
        messagebox.showinfo("Sucesso", "Fila do Redis e base de resultados limpas com sucesso!")
        log_text.insert(tk.END, ">>> Redis limpo manualmente.\n")
    except redis.ConnectionError:
        messagebox.showerror("Erro", "Não foi possível conectar ao Redis.")

def run_master():
    senha_alvo = entrada_senha.get()
    
    if not senha_alvo:
        messagebox.showwarning("Aviso", "Digite a senha alvo que os Workers deverão procurar!")
        return
        
    comprimento = len(senha_alvo)
    
    btn_iniciar.config(state=tk.DISABLED)
    log_text.insert(tk.END, f"\n>>> Despachando ataque para senhas de tamanho {comprimento}...\n")
    
    # Roda a função principal numa trhead separada para não travar a GUI
    def target():
        try:
            # Modificando em tempo real do mestre_disparador
            import mestre_disparador
            log_text.insert(tk.END, ">>> Todas as tarefas foram enviadas para o Redis com sucesso.\n")
            log_text.insert(tk.END, ">>> Acompanhe o progresso nos terminais dos seus Workers!\n")
            
            # Trava aqui esperando o resultado da rede inteira e do relogio
            resultado_final = mestre_disparador.simular_ataque(senha_alvo, comprimento)
            log_text.insert(tk.END, f"{resultado_final}\n")
            messagebox.showinfo("SUCESSO", f"Quebra concluida! Leia os logs pra ver o tempo e a senha.")
        except Exception as e:
            log_text.insert(tk.END, f">>> ERRO: {str(e)}\n")
        finally:
            btn_iniciar.config(state=tk.NORMAL)

    threading.Thread(target=target, daemon=True).start()

# Configuração da Janela
root = tk.Tk()
root.title("Painel de Controle - Ataque Distribuído")
root.geometry("600x450")
root.configure(padx=20, pady=20)

titulo = tk.Label(root, text="Servidor Central (Mestre)", font=("Arial", 16, "bold"))
titulo.pack(pady=(0, 10))

# Status do Redis
status_frame = tk.Frame(root)
status_frame.pack(fill=tk.X, pady=5)
lbl_redis = tk.Label(status_frame, text="Status do Redis:", font=("Arial", 10))
lbl_redis.pack(side=tk.LEFT)

if check_redis_connection():
    lbl_status = tk.Label(status_frame, text="Conectado / Online", fg="green", font=("Arial", 10, "bold"))
else:
    lbl_status = tk.Label(status_frame, text="Desconectado (Inicie o Docker!)", fg="red", font=("Arial", 10, "bold"))
lbl_status.pack(side=tk.LEFT, padx=10)

# Entrada da Senha
frame_input = tk.Frame(root)
frame_input.pack(fill=tk.X, pady=15)
tk.Label(frame_input, text="Senha Alvo (Para gerar a hash que a rede vai procurar): ", font=("Arial", 10)).pack(side=tk.LEFT)
entrada_senha = tk.Entry(frame_input, width=20, font=("Arial", 12))
entrada_senha.pack(side=tk.LEFT, padx=5)
entrada_senha.insert(0, "creme")

# Botões de Ação
frame_acoes = tk.Frame(root)
frame_acoes.pack(pady=10)

btn_limpar = tk.Button(frame_acoes, text="Limpar Fila do Redis", command=clear_redis, width=20, bg="#ffcccb")
btn_limpar.pack(side=tk.LEFT, padx=10)

btn_iniciar = tk.Button(frame_acoes, text="Disparar Ordem de Ataque", command=run_master, width=25, bg="#90ee90", font=("Arial", 10, "bold"))
btn_iniciar.pack(side=tk.LEFT, padx=10)

# Console de Logs
tk.Label(root, text="Terminal Mestre:", font=("Arial", 10, "bold")).pack(anchor="w", pady=(15, 0))
log_text = tk.Text(root, height=10, bg="black", fg="white", font=("Consolas", 10))
log_text.pack(fill=tk.BOTH, expand=True)

log_text.insert(tk.END, ">>> Painel iniciado. Aguardando comandos...\n")
if not check_redis_connection():
     log_text.insert(tk.END, ">>> AVISO: Configure e inicie seu Redis antes de disparar!\n")

root.mainloop()
