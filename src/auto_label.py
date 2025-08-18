"""auto_label.py
Auto-label frames using a detector (ultralytics YOLOv8 recommended).
Generates YOLO-format .txt labels next to each image.
"""
import os, argparse, glob, sys
from pathlib import Path
from tqdm import tqdm

def auto_label(frames_dir, out_dir, model_path='yolov8m.pt', conf_thresh=0.35, iou_thresh=0.5, imgsz=640):
    try:
        from ultralytics import YOLO
    except Exception as e:
        raise RuntimeError('ultralytics library is required. pip install ultralytics') from e
    
    # Normalizar caminhos para evitar problemas de codificação
    frames_dir = os.path.abspath(frames_dir)
    out_dir = os.path.abspath(out_dir)
    
    print(f"Frames directory: {frames_dir}")
    print(f"Output directory: {out_dir}")
    
    os.makedirs(out_dir, exist_ok=True)
    
    try:
        model = YOLO(model_path)
        print(f"✅ Model loaded: {model_path}")
    except Exception as e:
        print(f"❌ Error loading model: {e}")
        raise
    
    # Buscar imagens com extensões comuns
    image_extensions = ['*.jpg', '*.jpeg', '*.png', '*.bmp', '*.tiff']
    images = []
    
    for ext in image_extensions:
        pattern = os.path.join(frames_dir, ext)
        try:
            found = glob.glob(pattern)
            images.extend(found)
        except Exception as e:
            print(f"Warning: Could not search for {ext}: {e}")
    
    images = sorted(images)
    
    if not images:
        print(f"❌ No images found in {frames_dir}")
        return 0
    
    print(f"Starting auto-labeling with model: {model_path}")
    print(f"Confidence threshold: {conf_thresh}")
    print(f"IoU threshold: {iou_thresh}")
    print(f"Image size: {imgsz}")
    print(f"Found {len(images)} images to process")
    
    processed_count = 0
    
    for img in tqdm(images, desc='labeling'):
        try:
            # Verificar se o arquivo existe e é legível
            if not os.path.exists(img):
                print(f"Warning: Image not found: {img}")
                continue
                
            # Use advanced parameters for better detection
            preds = model(img, conf=conf_thresh, iou=iou_thresh, imgsz=imgsz, verbose=False)[0]
            txt_lines = []
            h, w = None, None
            
            import cv2
            im = cv2.imread(img)
            if im is not None:
                h, w = im.shape[:2]
            else:
                print(f"Warning: Could not read image: {img}")
                continue
            
            boxes = getattr(preds, 'boxes')
            if boxes is not None and getattr(boxes, 'xyxy', None) is not None:
                xyxy = boxes.xyxy.tolist()
                cls_list = boxes.cls.tolist()
                
                for box, cls in zip(xyxy, cls_list):
                    x1, y1, x2, y2 = box
                    if w is None or h is None:
                        continue
                    
                    # Convert to YOLO format (normalized coordinates)
                    cx = ((x1 + x2) / 2) / w
                    cy = ((y1 + y2) / 2) / h
                    bw = (x2 - x1) / w
                    bh = (y2 - y1) / h
                    
                    # IMPORTANT: Use class 0 for all detections
                    # This ensures compatibility with our single-class dataset
                    txt_lines.append(f"0 {cx:.6f} {cy:.6f} {bw:.6f} {bh:.6f}")
            
            # Salvar label
            img_name = Path(img).stem
            out_txt = os.path.join(out_dir, f"{img_name}.txt")
            
            with open(out_txt, 'w', encoding='utf-8') as f:
                f.write('\n'.join(txt_lines))
            
            processed_count += 1
            
        except Exception as e:
            print(f"Error processing {img}: {e}")
            continue
    
    print(f"✅ Auto-labeling completed! Processed {processed_count}/{len(images)} images")
    print(f"📁 Labels saved to: {out_dir}")
    print(f"💡 All detections converted to class 0 for single-class training")
    
    return processed_count

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--frames', required=True, help='Directory containing frames to label')
    p.add_argument('--out', required=True, help='Output directory for labels')
    p.add_argument('--model', default='yolov8n.pt', help='YOLO model to use for detection')
    p.add_argument('--conf', type=float, default=0.35, help='Confidence threshold')
    p.add_argument('--iou', type=float, default=0.5, help='IoU threshold for NMS')
    p.add_argument('--imgsz', type=int, default=640, help='Image size for inference')
    args = p.parse_args()
    
    try:
        n = auto_label(args.frames, args.out, model_path=args.model, conf_thresh=args.conf, iou_thresh=args.iou, imgsz=args.imgsz)
        print(f"🎯 Successfully labeled {n} images")
    except Exception as e:
        print(f"❌ Auto-labeling failed: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
