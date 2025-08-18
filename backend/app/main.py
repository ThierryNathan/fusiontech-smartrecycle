from fastapi import FastAPI, UploadFile, File, HTTPException, Query, Request
from fastapi.responses import FileResponse, HTMLResponse, PlainTextResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlmodel import select
import os, aiofiles, uuid, subprocess, shlex, time, shutil
from .db import init_db, get_session
from .models import Product, Video
from .tasks import start_task, get_task
from .webcam import router as webcam_router
from .labeler import router as labeler_router

# Modelos Pydantic para validação
class ProductCreate(BaseModel):
    name: str
    description: str = ""

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
STORAGE = os.getenv('SMARTRECYCLE_STORAGE', os.path.join(BASE_DIR, '..', 'storage'))
os.makedirs(STORAGE, exist_ok=True)
for sub in ['raw','frames','labels','processed','tasks']:
    os.makedirs(os.path.join(STORAGE, sub), exist_ok=True)

app = FastAPI(title='SmartRecycle Simple UI')

# CORS for local dev (frontend served by backend so not strictly necessary)
app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

# Incluir rotas de webcam
app.include_router(webcam_router, prefix="/api/webcam", tags=["webcam"])
app.include_router(labeler_router, prefix="/api/labeler", tags=["labeler"])

# Configurar templates e arquivos estáticos
static_dir = os.path.join(BASE_DIR, 'static')
templates = Jinja2Templates(directory=static_dir)

# Montar arquivos estáticos ANTES das rotas
app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get('/', response_class=HTMLResponse)
def index(request: Request):
    # Render index.html (Jinja used only to easily set some env if needed)
    return templates.TemplateResponse('index.html', {'request': request})

@app.get('/webcam', response_class=HTMLResponse)
def webcam_page(request: Request):
    # Render webcam.html
    return templates.TemplateResponse('webcam.html', {'request': request})

@app.get('/test', response_class=HTMLResponse)
def test_page(request: Request):
    # Render test.html
    return templates.TemplateResponse('test.html', {'request': request})

@app.get('/simple', response_class=HTMLResponse)
def simple_page(request: Request):
    # Render index_simple.html
    return templates.TemplateResponse('index_simple.html', {'request': request})

@app.get('/labeler', response_class=HTMLResponse)
def labeler_page(request: Request):
    # Render labeler.html
    return templates.TemplateResponse('labeler.html', {'request': request})

@app.on_event('startup')
def on_startup():
    init_db()

@app.get('/api/test', tags=['test'])
def test_api():
    """Endpoint de teste para verificar se a API está funcionando"""
    return {
        "status": "ok",
        "message": "SmartRecycle API funcionando!",
        "timestamp": time.time()
    }

# API endpoints (same behavior as before)
@app.post('/api/products', tags=['products'])
def create_product(product: ProductCreate):
    with get_session() as s:
        p = Product(name=product.name, description=product.description)
        s.add(p)
        s.commit()
        s.refresh(p)
        return p

@app.get('/api/products')
def list_products():
    with get_session() as s:
        return s.exec(select(Product)).all()

@app.delete('/api/products/{product_id}', tags=['products'])
def delete_product(product_id: int):
    with get_session() as s:
        product = s.get(Product, product_id)
        if not product:
            raise HTTPException(status_code=404, detail='Product not found')
        
        # Remover arquivos associados
        try:
            import shutil
            for subdir in ['raw', 'frames', 'labels', 'processed']:
                dir_path = os.path.join(STORAGE, subdir, str(product_id))
                if os.path.exists(dir_path):
                    shutil.rmtree(dir_path)
        except Exception as e:
            print(f"Warning: Could not remove files for product {product_id}: {e}")
        
        s.delete(product)
        s.commit()
        return {'message': 'Product deleted successfully'}

@app.delete('/api/videos/{video_id}', tags=['videos'])
def delete_video(video_id: int):
    with get_session() as s:
        video = s.get(Video, video_id)
        if not video:
            raise HTTPException(status_code=404, detail='Video not found')
        
        # Remover arquivo físico
        try:
            if os.path.exists(video.path):
                os.remove(video.path)
                print(f"Removed video file: {video.path}")
        except Exception as e:
            print(f"Warning: Could not remove video file {video.path}: {e}")
        
        # Remover do banco
        s.delete(video)
        s.commit()
        return {'message': 'Video deleted successfully'}

@app.post('/api/products/{product_id}/upload', tags=['products'])
async def upload_video(product_id: int, file: UploadFile = File(...)):
    with get_session() as s:
        p = s.get(Product, product_id)
        if not p:
            raise HTTPException(status_code=404, detail='product not found')
    dest_dir = os.path.join(STORAGE, 'raw', str(product_id)); os.makedirs(dest_dir, exist_ok=True)
    # Normalizar extensão desejada
    orig_name = file.filename
    dest_path = os.path.join(dest_dir, orig_name)
    async with aiofiles.open(dest_path, 'wb') as out_file:
        content = await file.read(); await out_file.write(content)
    # Converter para MP4 se necessário e possível
    try:
        root, ext = os.path.splitext(dest_path)
        ext_lower = ext.lower()
        ffmpeg = shutil.which('ffmpeg')
        if ext_lower != '.mp4' and ffmpeg:
            mp4_path = root + '.mp4'
            # ffmpeg command: faststart, h264, yuv420p for compatibility
            cmd = [ffmpeg, '-y', '-i', dest_path, '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-c:a', 'aac', mp4_path]
            print(f"Converting to MP4 via ffmpeg: {' '.join(cmd)}")
            proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            if proc.returncode == 0 and os.path.exists(mp4_path):
                try:
                    os.remove(dest_path)
                except Exception:
                    pass
                dest_path = mp4_path
            else:
                print("ffmpeg conversion failed:")
                print(proc.stderr[:2000])
    except Exception as e:
        print(f"Video conversion error: {e}")
    with get_session() as s:
        vid = Video(product_id=product_id, filename=file.filename, path=dest_path); s.add(vid); s.commit(); s.refresh(vid)
    return {'video_id': vid.id, 'path': dest_path}

@app.get('/api/products/{product_id}/videos')
def list_videos(product_id: int):
    with get_session() as s:
        vids = s.exec(select(Video).where(Video.product_id == product_id)).all()
        return vids

@app.post('/api/products/{product_id}/extract', tags=['processing'])
def extract_frames_endpoint(product_id: int, fps: float = 2.0):
    with get_session() as s:
        videos = s.exec(select(Video).where(Video.product_id == product_id)).all()
        if not videos:
            raise HTTPException(status_code=404, detail='no video for product')
        vid = videos[-1]
    
    # Usar caminhos absolutos para evitar problemas de codificação
    frames_dir = os.path.abspath(os.path.join(STORAGE, 'frames', str(product_id)))
    os.makedirs(frames_dir, exist_ok=True)
    
    script = os.path.abspath(os.path.join(os.path.dirname(BASE_DIR), 'src', 'extract_frames.py'))
    video_path = os.path.abspath(vid.path)
    
    # Use start_task to run in background with metadata
    cmd = f'python "{script}" --video "{video_path}" --out "{frames_dir}" --fps {fps}'
    task_id = start_task(cmd, cwd=os.path.dirname(BASE_DIR), meta={'type': 'extract', 'product_id': product_id})
    return {'task_id': task_id}

@app.post('/api/products/{product_id}/autolabel', tags=['processing'])
def autolabel_endpoint(product_id: int, model: str = 'yolov8m.pt', conf: float = 0.35, iou: float = 0.5, imgsz: int = 640):
    # Usar caminhos absolutos para evitar problemas de codificação
    frames_dir = os.path.abspath(os.path.join(STORAGE, 'frames', str(product_id)))
    labels_dir = os.path.abspath(os.path.join(STORAGE, 'labels', str(product_id)))
    os.makedirs(labels_dir, exist_ok=True)
    
    script = os.path.abspath(os.path.join(os.path.dirname(BASE_DIR), 'src', 'auto_label.py'))
    cmd = f'python "{script}" --frames "{frames_dir}" --out "{labels_dir}" --model {model} --conf {conf} --iou {iou} --imgsz {imgsz}'
    task_id = start_task(cmd, cwd=os.path.dirname(BASE_DIR), meta={'type': 'autolabel', 'product_id': product_id})
    return {'task_id': task_id}

@app.post('/api/products/{product_id}/prepare', tags=['processing'])
def prepare_dataset_endpoint(product_id: int, val: float = 0.15, test: float = 0.1):
    # Usar caminhos absolutos para evitar problemas de codificação
    frames_dir = os.path.abspath(os.path.join(STORAGE, 'frames', str(product_id)))
    labels_dir = os.path.abspath(os.path.join(STORAGE, 'labels', str(product_id)))
    processed_dir = os.path.abspath(os.path.join(STORAGE, 'processed', str(product_id)))
    
    script = os.path.abspath(os.path.join(os.path.dirname(BASE_DIR), 'src', 'prepare_dataset.py'))
    cmd = f'python "{script}" --frames "{frames_dir}" --labels "{labels_dir}" --out "{processed_dir}" --val {val} --test {test}' 
    task_id = start_task(cmd, cwd=os.path.dirname(BASE_DIR), meta={'type': 'prepare', 'product_id': product_id})
    return {'task_id': task_id, 'processed_path': processed_dir}

@app.post('/api/train', tags=['training'])
def train_endpoint(request: dict):
    # Extrair dados do body da requisição
    product_id = request.get('product_id')
    epochs = request.get('epochs', 10)
    
    if not product_id:
        raise HTTPException(status_code=400, detail='product_id is required')
    
    data = os.path.abspath(os.path.join(STORAGE, 'processed', str(product_id), 'dataset.yaml'))
    if not os.path.exists(data):
        raise HTTPException(status_code=400, detail=f'processed dataset not found for product {product_id}. Run prepare dataset first.')
    
    script = os.path.abspath(os.path.join(os.path.dirname(BASE_DIR), 'src', 'train.py'))
    run_name = f'run_{uuid.uuid4().hex[:8]}'
    cmd = f'python "{script}" --data "{data}" --cfg yolov8n.pt --epochs {epochs} --name {run_name}'
    task_id = start_task(cmd, cwd=os.path.dirname(BASE_DIR), meta={'type': 'train', 'product_id': product_id, 'run_name': run_name})
    return {'task_id': task_id, 'run_name': run_name, 'dataset_path': data}

@app.get('/api/tasks/{task_id}', tags=['tasks'])
def get_task_status(task_id: str):
    t = get_task(task_id)
    if not t:
        raise HTTPException(status_code=404, detail='task not found')
    logpath = os.path.join(STORAGE, 'tasks', f'{task_id}.log')
    return {'task': t, 'log': logpath if os.path.exists(logpath) else None}

@app.get('/api/products/{product_id}/frames')
def list_frames(product_id: int):
    d = os.path.join(STORAGE, 'frames', str(product_id))
    if not os.path.exists(d):
        return []
    files = sorted([f for f in os.listdir(d) if f.lower().endswith(('.jpg','.png'))])
    return files

@app.get('/api/storage/frames/{product_id}/{filename}')
def get_frame_file(product_id: int, filename: str):
    path = os.path.join(STORAGE, 'frames', str(product_id), filename)
    if not os.path.exists(path):
        raise HTTPException(status_code=404)
    return FileResponse(path, filename=filename)

@app.get('/api/debug/storage')
def debug_storage():
    """Endpoint para debug do sistema de storage"""
    debug_info = {
        'base_dir': BASE_DIR,
        'storage_path': STORAGE,
        'storage_exists': os.path.exists(STORAGE),
        'subdirs': {}
    }
    
    for sub in ['raw', 'frames', 'labels', 'processed', 'tasks']:
        sub_path = os.path.join(STORAGE, sub)
        debug_info['subdirs'][sub] = {
            'path': sub_path,
            'exists': os.path.exists(sub_path),
            'files': len(os.listdir(sub_path)) if os.path.exists(sub_path) else 0
        }
    
    return debug_info

@app.get('/api/debug/scripts')
def debug_scripts():
    """Endpoint para debug dos scripts Python"""
    scripts_dir = os.path.join(os.path.dirname(BASE_DIR), 'src')
    debug_info = {
        'scripts_dir': scripts_dir,
        'exists': os.path.exists(scripts_dir),
        'scripts': []
    }
    
    if os.path.exists(scripts_dir):
        for file in os.listdir(scripts_dir):
            if file.endswith('.py'):
                script_path = os.path.join(scripts_dir, file)
                debug_info['scripts'].append({
                    'name': file,
                    'path': script_path,
                    'exists': os.path.exists(script_path)
                })
    
    return debug_info

@app.get('/api/debug/dataset/{product_id}')
def debug_dataset(product_id: int):
    """Endpoint para debug do dataset de um produto específico"""
    try:
        processed_dir = os.path.join(STORAGE, 'processed', str(product_id))
        dataset_yaml = os.path.join(processed_dir, 'dataset.yaml')
        
        debug_info = {
            'product_id': product_id,
            'processed_dir': processed_dir,
            'processed_dir_exists': os.path.exists(processed_dir),
            'dataset_yaml': dataset_yaml,
            'dataset_yaml_exists': os.path.exists(dataset_yaml),
            'subdirs': {}
        }
        
        if os.path.exists(processed_dir):
            for subdir in ['images/train', 'images/val', 'images/test', 'labels/train', 'labels/val', 'labels/test']:
                sub_path = os.path.join(processed_dir, subdir)
                debug_info['subdirs'][subdir] = {
                    'path': sub_path,
                    'exists': os.path.exists(sub_path),
                    'files': len(os.listdir(sub_path)) if os.path.exists(sub_path) else 0
                }
        
        return debug_info
        
    except Exception as e:
        return {'error': str(e)}
