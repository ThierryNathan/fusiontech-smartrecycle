"""train.py
Wrapper to run training. This example uses ultralytics (YOLOv8).
"""
import argparse
import os

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--data', required=True, help='dataset yaml for training')
    p.add_argument('--cfg', default='yolov8n.pt')
    p.add_argument('--epochs', type=int, default=50)
    p.add_argument('--batch-size', type=int, default=16)
    p.add_argument('--name', default='run')
    args = p.parse_args()

    # Verify dataset.yaml exists
    if not os.path.exists(args.data):
        raise RuntimeError(f'Dataset file not found: {args.data}')
    
    print(f"Starting training with:")
    print(f"  Dataset: {args.data}")
    print(f"  Model: {args.cfg}")
    print(f"  Epochs: {args.epochs}")
    print(f"  Batch size: {args.batch_size}")
    print(f"  Run name: {args.name}")

    try:
        from ultralytics import YOLO
        print("✅ Ultralytics imported successfully")
    except Exception as e:
        raise RuntimeError('ultralytics library is required. pip install ultralytics') from e

    try:
        # Load model
        if args.cfg.endswith('.pt'):
            # Load pre-trained model
            model = YOLO(args.cfg)
            print(f"✅ Loaded pre-trained model: {args.cfg}")
        else:
            # Create new model from scratch
            model = YOLO(args.cfg)
            print(f"✅ Created new model from config: {args.cfg}")
        
        # Start training
        print("🚀 Starting training...")
        results = model.train(
            data=args.data, 
            epochs=args.epochs, 
            batch=args.batch_size, 
            name=args.name,
            verbose=True
        )
        
        print("✅ Training completed successfully!")
        print(f"Results saved in: {results.save_dir}")
        
    except Exception as e:
        print(f"❌ Training failed: {str(e)}")
        raise

if __name__ == '__main__':
    main()
