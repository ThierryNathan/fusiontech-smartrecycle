"""extract_frames.py
Simple frame extractor using OpenCV.
"""
import cv2, os, argparse, math
from tqdm import tqdm

def extract_frames(video_path, out_dir, fps=None, step=None):
    print(f"Starting frame extraction:")
    print(f"  Video: {video_path}")
    print(f"  Output: {out_dir}")
    print(f"  FPS: {fps}")
    
    os.makedirs(out_dir, exist_ok=True)
    print(f"Created output directory: {out_dir}")
    
    vid = cv2.VideoCapture(video_path)
    if not vid.isOpened():
        raise RuntimeError(f"Cannot open video {video_path}")
    
    video_fps = vid.get(cv2.CAP_PROP_FPS) or 30.0
    total = int(vid.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    print(f"Video info: {video_fps} fps, {total} frames")
    
    step_frames = None
    if fps:
        step_frames = max(1, math.floor(video_fps / fps))
    elif step:
        step_frames = int(step)
    else:
        step_frames = 1
    
    print(f"Extracting every {step_frames} frames")
    
    saved = 0
    for i in tqdm(range(total), desc='frames'):
        ret, frame = vid.read()
        if not ret:
            break
        if (i % step_frames) == 0:
            fname = os.path.join(out_dir, f"frame_{i:06d}.jpg")
            try:
                # Verificar se o diretório existe e é acessível
                if not os.path.exists(out_dir):
                    print(f"Output directory does not exist: {out_dir}")
                    continue
                
                # Tentar criar um arquivo de teste para verificar permissões
                test_file = os.path.join(out_dir, "test_write.tmp")
                try:
                    with open(test_file, 'w') as f:
                        f.write("test")
                    os.remove(test_file)
                except Exception as perm_error:
                    print(f"Permission error in directory {out_dir}: {perm_error}")
                    break
                
                # Usar caminho absoluto para garantir que cv2.imwrite funcione
                abs_fname = os.path.abspath(fname)
                
                # Tentar salvar o frame
                result = cv2.imwrite(abs_fname, frame, [cv2.IMWRITE_JPEG_QUALITY, 95])
                
                if result:
                    # Verificar se o arquivo foi realmente criado
                    if os.path.exists(abs_fname) and os.path.getsize(abs_fname) > 0:
                        saved += 1
                        if saved <= 5:  # Debug para os primeiros 5 frames
                            print(f"Saved frame {saved}: {abs_fname}")
                    else:
                        print(f"File not created or empty: {abs_fname}")
                else:
                    print(f"FAILED to save frame {i}: {abs_fname}")
                    # Tentar método alternativo usando PIL se cv2 falhar
                    try:
                        from PIL import Image
                        pil_img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                        pil_img.save(abs_fname, 'JPEG', quality=95)
                        if os.path.exists(abs_fname) and os.path.getsize(abs_fname) > 0:
                            saved += 1
                            print(f"Saved with PIL frame {saved}: {abs_fname}")
                    except Exception as pil_error:
                        print(f"PIL backup also failed: {pil_error}")
                        
            except Exception as e:
                print(f"ERROR saving frame {i}: {e}")
                import traceback
                print(f"Traceback: {traceback.format_exc()}")
    
    vid.release()
    print(f"Extraction complete! Saved {saved} frames to {out_dir}")
    
    # Verificar se os arquivos realmente existem
    try:
        actual_files = len([f for f in os.listdir(out_dir) if f.lower().endswith('.jpg')])
        print(f"Verification: {actual_files} files found in output directory")
    except Exception as e:
        print(f"ERROR verifying output: {e}")
    
    return saved

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--video', required=True, help='path to input video')
    p.add_argument('--out', required=True, help='output directory for frames')
    p.add_argument('--fps', type=float, help='desired fps to sample (overrides step)')
    p.add_argument('--step', type=int, help='save 1 frame every N frames')
    args = p.parse_args()
    n = extract_frames(args.video, args.out, fps=args.fps, step=args.step)
    print(f"Saved {n} frames")


if __name__ == '__main__':
    main()
