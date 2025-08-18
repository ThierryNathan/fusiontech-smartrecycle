"""inference.py
Run model on a video and save annotated output.
"""
import argparse, os
try:
    from ultralytics import YOLO
except Exception:
    YOLO = None
import cv2

def run_inference(video_path, model_path, out_path='outputs/annotated.mp4', conf=0.25):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    if YOLO is None:
        raise RuntimeError('ultralytics is required. pip install ultralytics')
    model = YOLO(model_path)
    vid = cv2.VideoCapture(video_path)
    if not vid.isOpened():
        raise RuntimeError('Cannot open video')
    fps = vid.get(cv2.CAP_PROP_FPS) or 30.0
    w = int(vid.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(vid.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(out_path, fourcc, fps, (w,h))
    while True:
        ret, frame = vid.read()
        if not ret:
            break
        res = model(frame)[0]
        boxes = getattr(res, 'boxes')
        if boxes is not None and getattr(boxes, 'xyxy', None) is not None:
            for box in boxes.xyxy.tolist():
                x1,y1,x2,y2 = map(int, box)
                cv2.rectangle(frame, (x1,y1), (x2,y2), (0,255,0), 2)
        out.write(frame)
    vid.release()
    out.release()
    return out_path

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--video', required=True)
    p.add_argument('--model', required=True)
    p.add_argument('--out', default='outputs/annotated.mp4')
    args = p.parse_args()
    out = run_inference(args.video, args.model, args.out)
    print('Saved annotated video to', out)

if __name__ == '__main__':
    main()
