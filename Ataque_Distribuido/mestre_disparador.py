import os
from dotenv import load_dotenv
from celery_worker import quebrar_bloco, caracteres
import hashlib
import redis
import time

load_dotenv()

def simular_ataque(alvo, max_length):
    """
    Função principal que você rodará na sua máquina Mestre.
    """
    print(f"[*] Preparando ataque distribuído na senha: {alvo}")
    
    # Prepara alvo - Hashes que serão passados a todos
    encoded_data = alvo.encode('utf-8')
    t_md5 = hashlib.md5(encoded_data).hexdigest()
    t_sha1 = hashlib.sha1(encoded_data).hexdigest()
    
    # Limpa a flag (se tiver alguma rodada anterior gravada no banco redis 1)
    redis_host = os.getenv('REDIS_HOST', 'localhost')
    redis_port = int(os.getenv('REDIS_PORT', 6379))
    redis_password = os.getenv('REDIS_PASSWORD', '')

    red = redis.Redis(host=redis_host, port=redis_port, password=redis_password, db=0)
    red.delete('senha_encontrada')
    
    start_time_mestre = time.time()
    
    # Calcula tudo
    total_combinacoes = len(caracteres) ** max_length
    print(f"[*] Total de combinações a serem testadas: {total_combinacoes}")
    
    # Tamanho de bloco = o trabalho que cada máquina escrava deve fazer até pedir mais
    tamanho_bloco = 2_000_000
    
    print("[*] Despachando blocos para a fila do Celery... (Isso pode demorar alguns segundos se forem muitos)")
    blocos_enviados = 0
    
    for i in range(0, total_combinacoes, tamanho_bloco):
        fim = min(i + tamanho_bloco, total_combinacoes)
        
        # O .delay() não executa a função, ele joga os parâmetros na fila do Redis
        # para que qualquer amigo lendo a fila pegue e processe
        quebrar_bloco.delay(i, fim, t_md5, t_sha1, max_length)
        blocos_enviados += 1
        
    print(f"[!] Sucesso. {blocos_enviados} blocos foram emparelhados e enviados para a rede distribuída!")
    # Fila de monitoramento aguardando a flag ser setada (Com Timeout de Segurança)
    print("\n[Mestre] Disparo concluído. Aguardando a nuvem trabalhar...")
    while True:
        resultado = red.get('senha_encontrada')
        if resultado:
            end_time_mestre = time.time()
            total_duration = end_time_mestre - start_time_mestre
            senha_real = resultado.decode('utf-8')
            msg = f"\nATAQUE FINALIZADO! Senha descoberta: '{senha_real}'\nTempo TOTAL de processamento distribuído: {total_duration:.2f} segundos."
            print(msg)
            return msg
        time.sleep(1)
