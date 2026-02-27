import hashlib
import time
import multiprocessing as mp

letras = "abcdefghijklmnopqrstuvwxyz"
numeros = "0123456789"
caracteres = letras + numeros

def worker(inicio, fim, target_md5, target_sha1, caracteres, tamanho, evento_encontrado, queue_resultados):
    """
    Função executada por cada processo. 
    Analisa apenas o intervalo numérico designado: de 'inicio' até 'fim'.
    """
    base = len(caracteres)
    
    for i in range(inicio, fim):
        # Verifica periodicamente se outro processo já encontrou a senha
        # Fazer isso a cada 1000 iteracoes reduz o peso de checar o lock do Evento
        if i % 1000 == 0 and evento_encontrado.is_set():
            return
            
        # Converte o índice numérico 'i' para a string (senha) correspondente
        idx = i
        res = []
        for _ in range(tamanho):
            res.append(caracteres[idx % base])
            idx //= base
        tentativa = "".join(res[::-1])
        
        encoded = tentativa.encode('utf-8')
        
        # Mantendo o cálculo de hash e comparação
        md5_h = hashlib.md5(encoded).hexdigest()
        sha1_h = hashlib.sha1(encoded).hexdigest()
        
        if md5_h == target_md5 and sha1_h == target_sha1:
            evento_encontrado.set()
            queue_resultados.put(tentativa)
            return

def controladora(target_password, tamanho_senha, num_processos):
    """
    Calcula as combinações totais, divide o trabalho e gerencia os processos.
    """
    encoded_data = target_password.encode('utf-8')
    target_md5 = hashlib.md5(encoded_data).hexdigest()
    target_sha1 = hashlib.sha1(encoded_data).hexdigest()
    
    total_combinacoes = len(caracteres) ** tamanho_senha
    tamanho_lote = total_combinacoes // num_processos
    
    evento_encontrado = mp.Event()
    queue_resultados = mp.Queue()
    
    processos = []
    time_start = time.time()
    
    for i in range(num_processos):
        inicio = i * tamanho_lote
        # O último processo pega todo o restante do intervalo para evitar perda devido a arredondamento
        if i == num_processos - 1:
            fim = total_combinacoes
        else:
            fim = inicio + tamanho_lote
            
        p = mp.Process(target=worker, args=(
            inicio, fim, target_md5, target_sha1, caracteres, 
            tamanho_senha, evento_encontrado, queue_resultados
        ))
        processos.append(p)
        p.start()
        
    for p in processos:
        p.join()
        
    total_time = time.time() - time_start
    
    senha_encontrada = None
    if not queue_resultados.empty():
        senha_encontrada = queue_resultados.get()
        
    return senha_encontrada, total_time


if __name__ == "__main__":
    senha_alvo = "creme"
    tamanho_fixo = len(senha_alvo) # Fixando o tamanho da senha a 5
    
    print(f"Senha original: {senha_alvo}")
    print(f"Tamanho fixo configurado: {tamanho_fixo}")
    total_combinacoes = len(caracteres) ** tamanho_fixo
    print(f"Total de combinações possíveis: {total_combinacoes}")
    
    encoded_data = senha_alvo.encode('utf-8')
    print(f"MD5 Alvo: {hashlib.md5(encoded_data).hexdigest()}")
    print(f"SHA1 Alvo: {hashlib.sha1(encoded_data).hexdigest()}\n")

    # Permitir testar com 1, 2, 4 processos para medir speedup
    for n_procs in [1, 2, 4]:
        print(f"--- Iniciando teste com {n_procs} processo(s) ---")
        encontrada, tempo = controladora(senha_alvo, tamanho_fixo, n_procs)
        
        if encontrada:
            print(f"> Senha encontrada: {encontrada}")
        else:
            print("> Senha não encontrada no espaço de busca.")
        print(f"> Tempo total: {tempo:.4f} segundos\n")