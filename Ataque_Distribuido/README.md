# HiveCrack-Distribuido

**HiveCrack-Distribuido** é um projeto acadêmico focado em demonstrar o poder de processamento paralelo e distribuído em simulações de ataques de força bruta. Utilizando arquitetura mestre-escravo, Celery e Redis, ele permite orquestrar múltiplos computadores na rede (Workers) para quebrar hashes de senha (MD5 e SHA-1) simultaneamente, reduzindo drasticamente o tempo de processamento necessário.

## Requisitos

- Python 3+
- Biblioteca `celery`, `redis` e `python-dotenv`.
- Servidor Redis (pode ser na nuvem, acessando através das variáveis de ambiente).

## Instalação

Abra no terminal a pasta do projeto e instale as dependências:

```bash
pip install celery redis python-dotenv
```

## Configuração do Banco de Dados (.env)

O projeto usa um arquivo `.env` no diretório principal para ler as credenciais de acesso ao seu servidor Redis. Se o arquivo ainda não existir, crie um arquivo chamado `.env` e coloque dentro dele:

```env
REDIS_HOST=seu-banco-redis.cloud.redislabs.com
REDIS_PORT=12345
REDIS_PASSWORD=SuaSenhaSecretaAqui
REDIS_DB=0
REDIS_URL=redis://default:SuaSenhaSecretaAqui@seu-banco-redis.cloud.redislabs.com:12345/0
```

> **Atenção**: Modifique a URL e as credenciais com os dados do seu banco do Redis Cloud ou Redis local, se necessário.

## Como rodar o projeto

Você pode utilizar os arquivos `.bat` disponíveis para facilitar a execução, ou acessar os comandos manualmente seguindo os passos abaixo:

### Passo 1 - Iniciar Worker (No seu computador e no dos amigos)

Cada computador querendo contribuir para o poder de processamento precisa rodar um worker. No terminal do diretório rodar:

```bash
celery -A celery_worker worker --loglevel=info -P gevent
```

### Passo 2 - Iniciar o Painel do Mestre

O computador que controla o ataque deve executar a interface do painel. Basta rodar:

```bash
python painel_mestre.py
```

Com o painel aberto, digite a senha alvo, verifique a conexão com o Redis, limpe a fila caso não seja a primeira rodada e depois clique em **Disparar Ordem de Ataque**. O painel dividirá todo o espaço de possibilidades em blocos e os deixará na fila.

### Entendendo a Estrutura

- **celery_worker.py**: Contém a lógica de buscar blocos na fila, processar e responder de volta. (O `celery_worker_AMIGO.py` serve à mesma finalidade).
- **mestre_disparador.py**: Contém as funções de setup que calculam as combinações e quebram tudo em blocos, dando a instrução global de quando o ataque acabou.
- **painel_mestre.py**: A interface gráfica que agrupa o botões de controle para quem orquestra.
