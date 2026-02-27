import os
import hashlib
from celery import Celery
import redis
import time
from dotenv import load_dotenv

load_dotenv()

# Configuração do Celery apontando para o Servidor Redis (Broker central)
# As credenciais agora são lidas do arquivo .env
REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))
REDIS_PASSWORD = os.getenv('REDIS_PASSWORD', '')

app = Celery('ataque_distribuido', broker=REDIS_URL)

# Conexão direta com o Redis para consultar a flag global de "senha encontrada"
redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, password=REDIS_PASSWORD, db=0)

letras = "abcdefghijklmnopqrstuvwxyz"
numeros = "0123456789"
caracteres = letras + numeros

@app.task
def quebrar_bloco(inicio, fim, target_md5, target_sha1, tamanho_senha):
    """
    Função que será executada pelos Workers (PC dos seus amigos).
    Cada worker pegará um lote diferente de inicio/fim.
    """
    base = len(caracteres)
    start_time = time.time()
    
    for i in range(inicio, fim):
        # A cada 1000 tentativas, verifica se alguém da rede já achou a senha centralmente
        if i % 1000 == 0:
            if redis_client.get('senha_encontrada'):
                return "Abortado (Outro Worker já encontrou)"
                
        # Calcula a tentativa baseada no índice
        idx = i
        res = []
        for _ in range(tamanho_senha):
            res.append(caracteres[idx % base])
            idx //= base
        tentativa = "".join(res[::-1])
        
        encoded = tentativa.encode('utf-8')
        
        md5_h = hashlib.md5(encoded).hexdigest()
        sha1_h = hashlib.sha1(encoded).hexdigest()
        
        if md5_h == target_md5 and sha1_h == target_sha1:
            duracao = time.time() - start_time
            # SUCESSO! Avisa a rede inteira imediatamente
            print(f"\n[!!!] SENHA ENCONTRADA POR ESTE WORKER: {tentativa} [!!!]")
            print(f"[TEMPO DO BLOCO] {duracao:.2f} segundos\n")
            redis_client.set('senha_encontrada', tentativa)
            return tentativa
            
    duracao = time.time() - start_time
    print(f"[-] Bloco finalizado em {duracao:.2f} segundos. Senha ausente.")
    return "Não encontrado neste bloco"
