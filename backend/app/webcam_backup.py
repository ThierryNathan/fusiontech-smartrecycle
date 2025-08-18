"""
Módulo para detecção em tempo real usando webcam
"""
import os
import cv2
import numpy as np
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import base64
from PIL import Image
import io
import json

router = APIRouter()

# Configurações
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
STORAGE = os.path.join(BASE_DIR, '..', 'storage')
MODELS_DIR = os.path.join(BASE_DIR, '..', 'runs', 'detect')

def get_latest_model():
    """Obtém o modelo mais recente treinado"""
    try:
        if not os.path.exists(MODELS_DIR):
            return None
            
        # Buscar diretórios de execução mais recentes
        runs = [d for d in os.listdir(MODELS_DIR) if d.startswith('run_')]
        if not runs:
            return None
            
        # Ordenar por data de modificação (mais recente primeiro)
        runs.sort(key=lambda x: os.path.getmtime(os.path.join(MODELS_DIR, x)), reverse=True)
        latest_run = runs[0]
        
        # Verificar se tem pesos treinados
        weights_dir = os.path.join(MODELS_DIR, latest_run, 'weights')
        if os.path.exists(weights_dir):
            best_weights = os.path.join(weights_dir, 'best.pt')
            if os.path.exists(best_weights):
                return best_weights
                
        return None
        
    except Exception as e:
        print(f"Erro ao buscar modelo: {e}")
        return None

def detect_objects_in_image(image_data, confidence=0.25):
    """Detecta objetos em uma imagem usando o modelo treinado"""
    try:
        print(f"Starting detection with confidence: {confidence}")
        
        # Verificar se ultralytics está disponível
        try:
            from ultralytics import YOLO
            print("Ultralytics YOLO importado com sucesso")
        except ImportError as e:
            print(f"Erro ao importar ultralytics: {e}")
            return {
                "success": False,
                "error": "ultralytics não está instalado. Execute: pip install ultralytics",
                "detections": [],
                "total_objects": 0
            }
        
        # Converter bytes para imagem PIL
        try:
            image = Image.open(io.BytesIO(image_data))
            print(f"Imagem carregada: {image.size}")
        except Exception as e:
            print(f"Erro ao carregar imagem: {e}")
            return {
                "success": False,
                "error": f"Erro ao carregar imagem: {str(e)}",
                "detections": [],
                "total_objects": 0
            }
        
        # Converter para numpy array (RGB)
        img_array = np.array(image.convert('RGB'))
        print(f"Array shape: {img_array.shape}")
        
        # Buscar modelo treinado
        model_path = get_latest_model()
        model_used = "default"
        
        try:
            if not model_path:
                # Usar modelo padrão se não houver modelo treinado
                print("Usando modelo padrao (nao treinado)")
                model = YOLO('yolov8n.pt')
                model_used = "default"
            else:
                # Usar modelo treinado
                print(f"Usando modelo treinado: {model_path}")
                # Verificar se o arquivo do modelo existe
                if not os.path.exists(model_path):
                    print(f"Modelo nao encontrado: {model_path}, usando padrao")
                    model = YOLO('yolov8n.pt')
                    model_used = "default"
                else:
                    model = YOLO(model_path)
                    model_used = "trained"
        except Exception as e:
            print(f"Erro ao carregar modelo: {e}, usando padrao")
            model = YOLO('yolov8n.pt')
            model_used = "default"
        
        # Executar detecção
        print("Executando deteccao...")
        try:
            results = model(img_array, conf=confidence, verbose=False)
            print(f"Deteccao executada, {len(results)} resultados")
        except Exception as e:
            print(f"Erro na deteccao: {e}")
            return {
                "success": False,
                "error": f"Erro na detecção: {str(e)}",
                "detections": [],
                "total_objects": 0
            }
        
        detections = []
        
        if results and len(results) > 0:
            result = results[0]
            print(f"Processando resultado: {result}")
            
            if result.boxes is not None and len(result.boxes) > 0:
                print(f"Encontradas {len(result.boxes)} deteccoes")
                
                try:
                    boxes = result.boxes.xyxy.cpu().numpy()
                    confidences = result.boxes.conf.cpu().numpy()
                    class_ids = result.boxes.cls.cpu().numpy()
                    
                    # Obter nomes das classes se disponível
                    class_names = model.names if hasattr(model, 'names') else {}
                    
                    for i, (box, conf, cls_id) in enumerate(zip(boxes, confidences, class_ids)):
                        x1, y1, x2, y2 = box
                        
                        # Obter nome da classe
                        class_name = class_names.get(int(cls_id), f"classe_{int(cls_id)}")
                        
                        # Determinar tipo de objeto baseado na classe e confiança
                        if any(keyword in class_name.lower() for keyword in ['bottle', 'can', 'paper', 'plastic', 'cup']):
                            if conf > 0.7:
                                object_type = "objeto_reciclavel"
                            else:
                                object_type = "possivel_reciclavel"
                        else:
                            object_type = f"{class_name}_detectado"
                        
                        detection = {
                            "id": i,
                            "type": object_type,
                            "class_name": class_name,
                            "confidence": float(conf),
                            "bbox": {
                                "x1": float(x1),
                                "y1": float(y1),
                                "x2": float(x2),
                                "y2": float(y2)
                            },
                            "area": float((x2 - x1) * (y2 - y1)),
                            "center": {
                                "x": float((x1 + x2) / 2),
                                "y": float((y1 + y2) / 2)
                            }
                        }
                        
                        detections.append(detection)
                        print(f"Deteccao {i}: {class_name} (conf: {conf:.2f})")
                        
                except Exception as e:
                    print(f"Erro ao processar deteccoes: {e}")
                    return {
                        "success": False,
                        "error": f"Erro ao processar detecções: {str(e)}",
                        "detections": [],
                        "total_objects": 0
                    }
            else:
                print("Nenhum objeto detectado")
        
        print(f"Deteccao concluida: {len(detections)} objetos encontrados")
        return {
            "success": True,
            "detections": detections,
            "total_objects": len(detections),
            "model_used": model_used,
            "confidence_threshold": confidence
        }
        
    except Exception as e:
        print(f"Erro geral na deteccao: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
        return {
            "success": False,
            "error": str(e),
            "detections": [],
            "total_objects": 0
        }

@router.post("/detect")
async def detect_objects(image: UploadFile = File(...), confidence: float = 0.25):
    """Endpoint para detecção de objetos em imagem"""
    try:
        # Validar arquivo
        if not image.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="Arquivo deve ser uma imagem")
        
        # Ler dados da imagem
        image_data = await image.read()
        
        # Executar detecção
        result = detect_objects_in_image(image_data, confidence)
        
        return JSONResponse(content=result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro na detecção: {str(e)}")

@router.get("/model-status")
async def get_model_status():
    """Retorna status do modelo disponível"""
    try:
        model_path = get_latest_model()
        
        if model_path:
            # Verificar informações do modelo
            model_size = os.path.getsize(model_path) / (1024 * 1024)  # MB
            model_age = os.path.getmtime(model_path)
            
            return {
                "model_available": True,
                "model_path": model_path,
                "model_size_mb": round(model_size, 2),
                "last_trained": model_age,
                "status": "ready"
            }
        else:
            return {
                "model_available": False,
                "status": "no_model",
                "message": "Nenhum modelo treinado encontrado. Use o modelo padrão."
            }
            
    except Exception as e:
        return {
            "model_available": False,
            "status": "error",
            "error": str(e)
        }

@router.post("/test-detection")
async def test_detection():
    """Endpoint de teste para verificar se a detecção está funcionando"""
    try:
        print("Iniciando teste de deteccao...")
        
        # Criar uma imagem de teste mais realista
        test_image = np.zeros((480, 640, 3), dtype=np.uint8)
        
        # Adicionar alguns elementos que podem ser detectados
        # Fundo colorido
        test_image[:, :] = [50, 50, 100]  # Azul escuro
        
        # Círculo (simular uma garrafa)
        cv2.circle(test_image, (160, 240), 50, (255, 255, 255), -1)
        cv2.circle(test_image, (160, 240), 40, (200, 200, 200), -1)
        
        # Retângulo (simular uma caixa)
        cv2.rectangle(test_image, (300, 150), (400, 300), (100, 200, 100), -1)
        
        # Adicionar alguns objetos cilíndricos
        cv2.ellipse(test_image, (500, 200), (30, 80), 0, 0, 360, (150, 150, 255), -1)
        
        print("Imagem de teste criada")
        
        # Converter para bytes usando PIL para melhor compatibilidade
        try:
            pil_image = Image.fromarray(test_image)
            img_byte_arr = io.BytesIO()
            pil_image.save(img_byte_arr, format='JPEG', quality=85)
            image_data = img_byte_arr.getvalue()
            print(f"Imagem convertida para bytes: {len(image_data)} bytes")
        except Exception as e:
            print(f"Erro na conversao: {e}")
            # Fallback para cv2
            _, buffer = cv2.imencode('.jpg', test_image)
            image_data = buffer.tobytes()
            print(f"Fallback - Imagem convertida: {len(image_data)} bytes")
        
        # Testar detecção com confiança baixa para maior chance de detecção
        print("Executando deteccao de teste...")
        result = detect_objects_in_image(image_data, confidence=0.1)
        print(f"Resultado do teste: {result}")
        
        # Verificar se o sistema está funcionando básico
        if result["success"]:
            message = f"Sistema funcionando! Modelo: {result['model_used']}"
            if result["total_objects"] > 0:
                message += f" - {result['total_objects']} objetos detectados"
            else:
                message += " - Nenhum objeto detectado (normal para imagem de teste)"
        else:
            message = f"Erro na deteccao: {result.get('error', 'Erro desconhecido')}"
        
        return {
            "success": result["success"],
            "test_result": result,
            "message": message,
            "image_size": f"{test_image.shape[1]}x{test_image.shape[0]}",
            "image_bytes": len(image_data)
        }
        
    except Exception as e:
        print(f"Erro no teste de deteccao: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
        return {
            "success": False,
            "error": str(e),
            "message": "Erro no sistema de detecção"
        }

@router.get("/debug")
async def debug_webcam():
    """Endpoint de debug para verificar configurações"""
    try:
        import sys
        import platform
        
        debug_info = {
            "python_version": sys.version,
            "platform": platform.platform(),
            "base_dir": BASE_DIR,
            "storage": STORAGE,
            "models_dir": MODELS_DIR,
            "model_status": {},
            "dependencies": {}
        }
        
        # Verificar modelo
        model_path = get_latest_model()
        debug_info["model_status"] = {
            "model_path": model_path,
            "model_exists": os.path.exists(model_path) if model_path else False
        }
        
        # Verificar dependências
        try:
            import ultralytics
            debug_info["dependencies"]["ultralytics"] = ultralytics.__version__
        except ImportError:
            debug_info["dependencies"]["ultralytics"] = "NOT_INSTALLED"
        
        try:
            import cv2
            debug_info["dependencies"]["opencv"] = cv2.__version__
        except ImportError:
            debug_info["dependencies"]["opencv"] = "NOT_INSTALLED"
        
        try:
            from PIL import Image
            debug_info["dependencies"]["PIL"] = Image.__version__ if hasattr(Image, '__version__') else "AVAILABLE"
        except ImportError:
            debug_info["dependencies"]["PIL"] = "NOT_INSTALLED"
        
        try:
            import numpy as np
            debug_info["dependencies"]["numpy"] = np.__version__
        except ImportError:
            debug_info["dependencies"]["numpy"] = "NOT_INSTALLED"
        
        return debug_info
        
    except Exception as e:
        return {
            "error": str(e)
        }
