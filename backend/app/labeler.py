import os
import json
from typing import List, Dict, Any
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from PIL import Image

router = APIRouter()

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
REPO_ROOT = os.path.dirname(BASE_DIR)
STORAGE = os.getenv('SMARTRECYCLE_STORAGE', os.path.join(BASE_DIR, '..', 'storage'))


class BoxPixel(BaseModel):
    class_id: int
    x1: float
    y1: float
    x2: float
    y2: float


class SaveLabelRequest(BaseModel):
    product_id: int
    filename: str  # image filename (e.g., frame_0001.jpg)
    width: int     # image width in pixels
    height: int    # image height in pixels
    boxes: List[BoxPixel]

class SaveCustomLabelRequest(BaseModel):
    product_id: int
    filename: str
    box_index: int
    custom_text: str


def _processed_dataset_yaml(product_id: int) -> str:
    return os.path.abspath(os.path.join(STORAGE, 'processed', str(product_id), 'dataset.yaml'))


def _labels_dir(product_id: int) -> str:
    return os.path.abspath(os.path.join(STORAGE, 'labels', str(product_id)))


def _frames_dir(product_id: int) -> str:
    return os.path.abspath(os.path.join(STORAGE, 'frames', str(product_id)))


def _label_path_for_image(product_id: int, filename: str) -> str:
    name, _ = os.path.splitext(filename)
    return os.path.join(_labels_dir(product_id), f"{name}.txt")


def _yolo_to_pixel(box_line: str, img_w: int, img_h: int):
    parts = box_line.strip().split()
    if len(parts) < 5:
        return None
    cid = int(float(parts[0]))
    xc, yc, w, h = map(float, parts[1:5])
    x1 = (xc - w / 2.0) * img_w
    y1 = (yc - h / 2.0) * img_h
    x2 = (xc + w / 2.0) * img_w
    y2 = (yc + h / 2.0) * img_h
    return {"class_id": cid, "x1": x1, "y1": y1, "x2": x2, "y2": y2}


def _pixel_to_yolo(box: Dict[str, Any], img_w: int, img_h: int) -> str:
    x1, y1, x2, y2 = box['x1'], box['y1'], box['x2'], box['y2']
    # clamp
    x1, x2 = max(0, min(img_w, x1)), max(0, min(img_w, x2))
    y1, y2 = max(0, min(img_h, y1)), max(0, min(img_h, y2))
    # ensure ordering
    if x2 < x1:
        x1, x2 = x2, x1
    if y2 < y1:
        y1, y2 = y2, y1
    w = x2 - x1
    h = y2 - y1
    if w <= 1 or h <= 1:
        return None
    xc = x1 + w / 2.0
    yc = y1 + h / 2.0
    xc /= img_w
    yc /= img_h
    w /= img_w
    h /= img_h
    cid = int(box.get('class_id', 0))
    return f"{cid} {xc:.6f} {yc:.6f} {w:.6f} {h:.6f}"


@router.get('/classes')
def get_classes(product_id: int):
    # Try processed dataset.yaml first
    try:
        ds_yaml = _processed_dataset_yaml(product_id)
        if os.path.exists(ds_yaml):
            import yaml
            with open(ds_yaml, 'r', encoding='utf-8') as f:
                cfg = yaml.safe_load(f)
            names = cfg.get('names')
            if isinstance(names, dict):
                # convert dict to list by index order
                names = [names[k] for k in sorted(names.keys(), key=lambda x: int(x))]
            if isinstance(names, list) and names:
                return {"classes": names}
    except Exception as e:
        print(f"classes: error reading dataset.yaml: {e}")

    # Try to get product name from database
    try:
        from .db import get_session
        from .models import Product
        with get_session() as session:
            product = session.get(Product, product_id)
            if product and product.name:
                return {"classes": [product.name]}
    except Exception as e:
        print(f"classes: error getting product name: {e}")

    # Fallback: try model names from webcam module
    try:
        from .webcam import load_yolo_model
        model, _ = load_yolo_model()
        names = getattr(model, 'names', None)
        if isinstance(names, dict):
            names = [names[k] for k in sorted(names.keys(), key=lambda x: int(x))]
        if isinstance(names, list) and names:
            return {"classes": names}
    except Exception as e:
        print(f"classes: error getting model names: {e}")

    # Default: try to get product name first, then fallback to object
    try:
        from .db import get_session
        from .models import Product
        with get_session() as session:
            product = session.get(Product, product_id)
            if product and product.name:
                return {"classes": [product.name]}
    except Exception as e:
        print(f"classes: final fallback - error getting product name: {e}")
    
    return {"classes": ["object"]}


@router.get('/label')
def get_label(product_id: int, filename: str):
    try:
        img_path = os.path.join(_frames_dir(product_id), filename)
        if not os.path.exists(img_path):
            raise HTTPException(status_code=404, detail='image not found')
        with Image.open(img_path) as im:
            w, h = im.size
        lp = _label_path_for_image(product_id, filename)
        boxes = []
        if os.path.exists(lp):
            with open(lp, 'r', encoding='utf-8') as f:
                for line in f:
                    box = _yolo_to_pixel(line, w, h)
                    if box:
                        boxes.append(box)
        
        # Get custom labels from database
        try:
            from .db import get_session
            from .models import CustomLabel
            with get_session() as session:
                custom_labels = session.query(CustomLabel).filter(
                    CustomLabel.product_id == product_id,
                    CustomLabel.filename == filename
                ).all()
                
                # Add custom text to boxes
                for custom_label in custom_labels:
                    if custom_label.box_index < len(boxes):
                        boxes[custom_label.box_index]['custom_text'] = custom_label.custom_text
        except Exception as e:
            print(f"Error loading custom labels: {e}")
        
        return {"width": w, "height": h, "boxes": boxes}
    except HTTPException:
        raise
    except Exception as e:
        return {"error": str(e), "boxes": []}


@router.post('/label/save')
def save_label(req: SaveLabelRequest):
    try:
        img_path = os.path.join(_frames_dir(req.product_id), req.filename)
        if not os.path.exists(img_path):
            raise HTTPException(status_code=404, detail='image not found')
        os.makedirs(_labels_dir(req.product_id), exist_ok=True)
        lines: List[str] = []
        for b in req.boxes:
            line = _pixel_to_yolo(b.dict(), req.width, req.height)
            if line:
                lines.append(line)
        lp = _label_path_for_image(req.product_id, req.filename)
        with open(lp, 'w', encoding='utf-8') as f:
            f.write("\n".join(lines) + ("\n" if lines else ""))
        return {"saved": True, "path": lp, "count": len(lines)}
    except HTTPException:
        raise
    except Exception as e:
        return {"saved": False, "error": str(e)}


@router.post('/label/custom/save')
def save_custom_label(req: SaveCustomLabelRequest):
    try:
        from .db import get_session
        from .models import CustomLabel
        
        with get_session() as session:
            # Check if custom label already exists
            existing = session.query(CustomLabel).filter(
                CustomLabel.product_id == req.product_id,
                CustomLabel.filename == req.filename,
                CustomLabel.box_index == req.box_index
            ).first()
            
            if existing:
                # Update existing
                existing.custom_text = req.custom_text
            else:
                # Create new
                custom_label = CustomLabel(
                    product_id=req.product_id,
                    filename=req.filename,
                    box_index=req.box_index,
                    custom_text=req.custom_text
                )
                session.add(custom_label)
            
            session.commit()
            return {"saved": True}
    except Exception as e:
        return {"saved": False, "error": str(e)}


@router.delete('/label/custom/{product_id}/{filename}/{box_index}')
def delete_custom_label(product_id: int, filename: str, box_index: int):
    try:
        from .db import get_session
        from .models import CustomLabel
        
        with get_session() as session:
            custom_label = session.query(CustomLabel).filter(
                CustomLabel.product_id == product_id,
                CustomLabel.filename == filename,
                CustomLabel.box_index == box_index
            ).first()
            
            if custom_label:
                session.delete(custom_label)
                session.commit()
                return {"deleted": True}
            else:
                return {"deleted": False, "error": "Custom label not found"}
    except Exception as e:
        return {"deleted": False, "error": str(e)}
