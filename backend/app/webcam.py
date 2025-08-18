"""
Módulo de webcam para SmartRecycle (versão aprimorada)

Melhorias:
- Carrega e cacheia o modelo YOLO uma vez por processo
- Procura pesos em caminhos locais e em runs/detect
- Processa resultados de forma robusta entre versões do ultralytics
- Adiciona endpoint `/model-names` para inspecionar classes carregadas
"""

import os
import io
import traceback
import numpy as np
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from PIL import Image

router = APIRouter()

# Configurações e caminhos
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
REPO_ROOT = os.path.dirname(BASE_DIR)
MODELS_DIR = os.path.join(REPO_ROOT, 'runs', 'detect')

# Cache do modelo para evitar reload em cada requisição
_MODEL = None
_MODEL_TYPE = None
_MODEL_PATH = None


def load_yolo_model():
    """Carrega o modelo YOLO e mantém em cache.

    Retorna (model, model_type) onde model_type é 'trained', 'local_default' ou 'default'.
    """
    try:
        from ultralytics import YOLO
    except Exception as e:
        raise Exception(f"Ultralytics não está disponível: {e}")

    global _MODEL, _MODEL_TYPE, _MODEL_PATH
    if _MODEL is not None:
        return _MODEL, _MODEL_TYPE

    # 1) tentar modelo treinado em runs/detect
    trained = get_latest_trained_model()
    if trained and os.path.exists(trained):
        try:
            print(f"Carregando modelo treinado: {trained}")
            _MODEL = YOLO(trained)
            _MODEL_TYPE = 'trained'
            _MODEL_PATH = os.path.abspath(trained)
            return _MODEL, _MODEL_TYPE
        except Exception as e:
            print(f"Falha ao carregar modelo treinado {trained}: {e}")

    # 2) procurar arquivo yolov8n.pt local no repositório (evita download)
    candidates = [
        os.path.join(BASE_DIR, '..', 'yolov8n.pt'),
        os.path.join(REPO_ROOT, 'yolov8n.pt'),
        os.path.join(BASE_DIR, '..', '..', 'yolov8n.pt')
    ]
    for cand in candidates:
        try_path = os.path.abspath(cand)
        if os.path.exists(try_path):
            try:
                print(f"Carregando modelo local: {try_path}")
                _MODEL = YOLO(try_path)
                _MODEL_TYPE = 'local_default'
                _MODEL_PATH = try_path
                return _MODEL, _MODEL_TYPE
            except Exception as e:
                print(f"Falha ao carregar candidato {try_path}: {e}")

    # 3) fallback para nome padrão (pode acionar download se não existir localmente)
    try:
        print("Carregando modelo padrão 'yolov8n.pt' (pode baixar se necessário)")
        _MODEL = YOLO('yolov8n.pt')
        _MODEL_TYPE = 'default'
        _MODEL_PATH = 'yolov8n.pt'
        return _MODEL, _MODEL_TYPE
    except Exception as e:
        raise Exception(f"Falha ao carregar modelo padrão: {e}")


def get_latest_trained_model():
    """Retorna caminho para best.pt ou last.pt do run mais recente em runs/detect, se existir."""
    try:
        if not os.path.exists(MODELS_DIR):
            return None

        runs = [d for d in os.listdir(MODELS_DIR) if d.startswith('run_')]
        if not runs:
            return None

        runs.sort(key=lambda x: os.path.getmtime(os.path.join(MODELS_DIR, x)), reverse=True)
        latest = runs[0]
        best = os.path.join(MODELS_DIR, latest, 'weights', 'best.pt')
        last = os.path.join(MODELS_DIR, latest, 'weights', 'last.pt')
        if os.path.exists(best):
            return best
        if os.path.exists(last):
            return last
        return None
    except Exception as e:
        print(f"Erro ao localizar modelo treinado: {e}")
        return None


def detect_objects_simple(image_data, confidence=0.25):
    """Detecta objetos em uma imagem (bytes) e retorna lista de detecções.

    Saída: dict com keys: success, detections, total_objects, model_used, confidence_threshold
    """
    try:
        print("=== INICIANDO DETECÇÃO ===")
        print(f"Confiança: {confidence}")
        print(f"Imagem bytes: {len(image_data)}")

        model, model_type = load_yolo_model()
        print(f"Modelo carregado: {model_type} (path={_MODEL_PATH})")

        # Abrir imagem via PIL e garantir RGB
        image = Image.open(io.BytesIO(image_data))
        if image.mode != 'RGB':
            image = image.convert('RGB')

        img_array = np.array(image)
        print(f"Imagem processada: {img_array.shape}")

        # Executar detecção
        print("Executando detecção YOLO...")
        results = model(img_array, conf=confidence, verbose=False)
        print(f"Detecção: {len(results)} resultados")

        detections = []
        if results and len(results) > 0:
            result = results[0]
            print(f"Resultado principal: {result}")

            # Tentar extrair as caixas de forma compatível
            try:
                if hasattr(result, 'boxes') and result.boxes is not None:
                    # Se boxes possuir atributos arrays (xyxy, conf, cls)
                    if hasattr(result.boxes, 'xyxy'):
                        boxes_xy = result.boxes.xyxy.cpu().numpy()
                        boxes_conf = result.boxes.conf.cpu().numpy()
                        boxes_cls = result.boxes.cls.cpu().numpy()
                    else:
                        # Fallback iterando sobre result.boxes
                        boxes_xy = []
                        boxes_conf = []
                        boxes_cls = []
                        for b in list(result.boxes):
                            try:
                                xy = b.xyxy.cpu().numpy()[0]
                                c = float(b.conf.cpu().numpy()[0])
                                cl = int(b.cls.cpu().numpy()[0])
                            except Exception:
                                continue
                            boxes_xy.append(xy)
                            boxes_conf.append(c)
                            boxes_cls.append(cl)

                    names = getattr(model, 'names', {})
                    for i, (xyxy, conf, cls_id) in enumerate(zip(boxes_xy, boxes_conf, boxes_cls)):
                        x1, y1, x2, y2 = xyxy
                        class_name = names.get(int(cls_id), f"classe_{int(cls_id)}") if names else f"classe_{int(cls_id)}"
                        det = {
                            'id': i,
                            'class_name': class_name,
                            'confidence': float(conf),
                            'bbox': {'x1': float(x1), 'y1': float(y1), 'x2': float(x2), 'y2': float(y2)}
                        }
                        detections.append(det)
                        print(f"Detecção {i+1}: {class_name} ({float(conf):.2f})")
                else:
                    print("Nenhuma caixa no resultado")
            except Exception as e:
                print(f"Erro ao processar resultados: {e}")
                print(traceback.format_exc())

        else:
            print("Nenhum resultado de detecção")

        return {
            'success': True,
            'detections': detections,
            'total_objects': len(detections),
            'model_used': model_type,
            'confidence_threshold': confidence
        }

    except Exception as e:
        print(f"Erro na detecção: {e}")
        print(traceback.format_exc())
        return {'success': False, 'error': str(e), 'detections': [], 'total_objects': 0}


@router.post("/detect")
async def detect_endpoint(image: UploadFile = File(...), confidence: float = 0.25):
    try:
        print(f"\n=== NOVA REQUISIÇÃO DE DETECÇÃO === file={image.filename} content_type={image.content_type} conf={confidence}")
        if not image.content_type or not image.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail='Arquivo deve ser uma imagem')

        image_data = await image.read()
        print(f"Imagem lida: {len(image_data)} bytes")
        result = detect_objects_simple(image_data, confidence)
        return JSONResponse(content=result)

    except Exception as e:
        print(f"Erro no endpoint /detect: {e}")
        raise HTTPException(status_code=500, detail=f"Erro na detecção: {str(e)}")


@router.get("/model-status")
async def model_status():
    try:
        trained = get_latest_trained_model()
        if trained and os.path.exists(trained):
            size_mb = os.path.getsize(trained) / (1024 * 1024)
            return {'model_available': True, 'model_path': trained, 'model_size_mb': round(size_mb, 2), 'status': 'ready'}
        return {'model_available': False, 'status': 'using_default', 'message': 'Usando modelo padrão YOLOv8n'}
    except Exception as e:
        return {'model_available': False, 'status': 'error', 'error': str(e)}


@router.post("/test")
async def test_detection():
    try:
        print("=== TESTE DO SISTEMA ===")
        test_img = Image.new('RGB', (640, 480), color='blue')
        import numpy as _np
        arr = _np.array(test_img)
        arr[200:280, 280:360] = [255, 255, 255]
        test_img = Image.fromarray(arr)
        buf = io.BytesIO(); test_img.save(buf, format='JPEG')
        image_data = buf.getvalue()
        result = detect_objects_simple(image_data, confidence=0.1)
        return {'success': True, 'test_result': result, 'message': 'Teste concluído com sucesso'}
    except Exception as e:
        print(f"Erro no teste: {e}")
        return {'success': False, 'error': str(e), 'message': 'Falha no teste'}


@router.get("/debug")
async def debug_info():
    try:
        import sys
        deps = {}
        try:
            import ultralytics; deps['ultralytics'] = ultralytics.__version__
        except Exception:
            deps['ultralytics'] = 'NOT_INSTALLED'
        try:
            import cv2; deps['opencv'] = cv2.__version__
        except Exception:
            deps['opencv'] = 'NOT_INSTALLED'
        try:
            from PIL import Image as PILImage; deps['pillow'] = getattr(PILImage, '__version__', 'AVAILABLE')
        except Exception:
            deps['pillow'] = 'NOT_INSTALLED'
        try:
            import numpy as _n; deps['numpy'] = _n.__version__
        except Exception:
            deps['numpy'] = 'NOT_INSTALLED'

        trained = get_latest_trained_model()
        return {
            'python_version': sys.version,
            'dependencies': deps,
            'models_dir': MODELS_DIR,
            'trained_model': {'path': trained, 'exists': os.path.exists(trained) if trained else False},
            'cached_model_path': _MODEL_PATH,
            'cached_model_loaded': _MODEL is not None,
            'status': 'OK'
        }
    except Exception as e:
        return {'status': 'ERROR', 'error': str(e)}


@router.get("/model-names")
async def model_names():
    try:
        model, _ = load_yolo_model()
        names = getattr(model, 'names', None)
        return {'loaded': True, 'model_path': _MODEL_PATH, 'names': names}
    except Exception as e:
        return {'loaded': False, 'error': str(e)}