import threading, subprocess, uuid, os, shlex, time
from typing import Dict

# Corrigir caminho do storage
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
STORAGE = os.getenv('SMARTRECYCLE_STORAGE', os.path.join(BASE_DIR, '..', 'storage'))

TASKS: Dict[str, Dict] = {}

def _run_and_log(cmd, task_id, cwd=None):
    task = TASKS[task_id]
    task['status'] = 'running'
    
    # Criar diretório de tasks se não existir
    tasks_dir = os.path.join(STORAGE, 'tasks')
    os.makedirs(tasks_dir, exist_ok=True)
    
    logfile = os.path.join(tasks_dir, f'{task_id}.log')
    
    # Usar UTF-8 para evitar problemas de codificação no Windows
    with open(logfile, 'w', encoding='utf-8') as out:
        out.write(f'CMD: {cmd}\n\n')
        out.write(f'Working Directory: {cwd or os.getcwd()}\n')
        out.write(f'Storage Path: {STORAGE}\n\n')
        
        try:
            # Usar shell=True para Windows e melhor compatibilidade
            # Definir variáveis de ambiente para UTF-8
            env = os.environ.copy()
            env['PYTHONIOENCODING'] = 'utf-8'
            env['PYTHONUTF8'] = '1'
            
            p = subprocess.Popen(
                cmd, 
                shell=True, 
                stdout=subprocess.PIPE, 
                stderr=subprocess.STDOUT, 
                cwd=cwd, 
                text=True,
                encoding='utf-8',
                errors='replace',  # Substituir caracteres problemáticos
                env=env
            )
            
            for line in p.stdout:
                out.write(line)
                out.flush()
            
            p.wait()
            task['status'] = 'finished' if p.returncode == 0 else 'failed'
            task['return_code'] = p.returncode
            
            out.write(f'\n\nProcess finished with return code: {p.returncode}')
            
        except Exception as e:
            out.write(f'\nERROR: {str(e)}')
            task['status'] = 'failed'
            task['error'] = str(e)
    
    task['finished_at'] = time.time()

def start_task(cmd, cwd=None, meta=None):
    task_id = str(uuid.uuid4())
    TASKS[task_id] = {
        'id': task_id, 
        'cmd': cmd, 
        'status': 'pending', 
        'meta': meta or {}, 
        'created_at': time.time()
    }
    
    t = threading.Thread(target=_run_and_log, args=(cmd, task_id, cwd), daemon=True)
    t.start()
    return task_id

def get_task(task_id):
    return TASKS.get(task_id)