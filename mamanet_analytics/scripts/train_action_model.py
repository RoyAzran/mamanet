"""
Train YOLO action detection model for Mamanet.

Usage:
    python train_action_model.py --data path/to/data.yaml
    python train_action_model.py --data path/to/data.yaml --epochs 100 --batch 16
"""

import argparse
from pathlib import Path
import yaml


def create_data_yaml(data_dir: Path, output_path: Path) -> Path:
    """
    Create a YOLO data.yaml configuration file.
    
    Args:
        data_dir: Directory containing train/val folders with images and labels
        output_path: Path to save the data.yaml file
        
    Returns:
        Path to the created data.yaml file
    """
    # Mamanet action classes
    class_names = [
        "ball",
        "catch", 
        "throw",
        "jump_throw",
        "step_throw",
        "block_attempt",
        "foul_hit"
    ]
    
    data_config = {
        "path": str(data_dir.absolute()),
        "train": "train/images",
        "val": "val/images",
        "test": "test/images",  # Optional
        "nc": len(class_names),
        "names": class_names
    }
    
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w') as f:
        yaml.dump(data_config, f, default_flow_style=False)
    
    print(f"Created data config: {output_path}")
    return output_path


def train_model(
    data_yaml: Path,
    model_size: str = "n",  # n, s, m, l, x
    epochs: int = 100,
    batch_size: int = 16,
    img_size: int = 640,
    device: str = "0",
    project: str = "runs/train",
    name: str = "mamanet_actions"
):
    """
    Train a YOLOv8 model for action detection.
    
    Args:
        data_yaml: Path to data.yaml configuration
        model_size: Model size (n=nano, s=small, m=medium, l=large, x=xlarge)
        epochs: Number of training epochs
        batch_size: Batch size
        img_size: Image size for training
        device: CUDA device (0, 1, 2... or 'cpu')
        project: Project directory for outputs
        name: Experiment name
    """
    try:
        from ultralytics import YOLO
    except ImportError:
        print("Installing ultralytics...")
        import subprocess
        import sys
        subprocess.run([sys.executable, "-m", "pip", "install", "ultralytics"], check=True)
        from ultralytics import YOLO
    
    # Load pretrained model
    model_name = f"yolov8{model_size}.pt"
    print(f"Loading pretrained model: {model_name}")
    model = YOLO(model_name)
    
    # Train
    print(f"\n🚀 Starting training...")
    print(f"  Data: {data_yaml}")
    print(f"  Epochs: {epochs}")
    print(f"  Batch size: {batch_size}")
    print(f"  Image size: {img_size}")
    print(f"  Device: {device}")
    
    results = model.train(
        data=str(data_yaml),
        epochs=epochs,
        batch=batch_size,
        imgsz=img_size,
        device=device,
        project=project,
        name=name,
        patience=20,  # Early stopping patience
        save=True,
        plots=True,
        verbose=True
    )
    
    print(f"\n✅ Training complete!")
    print(f"  Best model: {project}/{name}/weights/best.pt")
    print(f"  Last model: {project}/{name}/weights/last.pt")
    
    return results


def validate_model(model_path: Path, data_yaml: Path):
    """Validate a trained model."""
    from ultralytics import YOLO
    
    model = YOLO(str(model_path))
    results = model.val(data=str(data_yaml))
    
    print("\n📊 Validation Results:")
    print(f"  mAP50: {results.box.map50:.4f}")
    print(f"  mAP50-95: {results.box.map:.4f}")
    
    return results


def main():
    parser = argparse.ArgumentParser(description="Train Mamanet action detection model")
    parser.add_argument("--data", "-d", required=True,
                        help="Path to data.yaml or data directory")
    parser.add_argument("--model", "-m", default="n", choices=["n", "s", "m", "l", "x"],
                        help="Model size (default: n for nano)")
    parser.add_argument("--epochs", "-e", type=int, default=100,
                        help="Training epochs (default: 100)")
    parser.add_argument("--batch", "-b", type=int, default=16,
                        help="Batch size (default: 16)")
    parser.add_argument("--imgsz", type=int, default=640,
                        help="Image size (default: 640)")
    parser.add_argument("--device", default="0",
                        help="CUDA device or 'cpu' (default: 0)")
    parser.add_argument("--validate", "-v", action="store_true",
                        help="Only validate existing model")
    parser.add_argument("--weights", "-w", 
                        help="Path to weights for validation")
    
    args = parser.parse_args()
    
    data_path = Path(args.data)
    script_dir = Path(__file__).parent.parent
    
    # If data is a directory, create data.yaml
    if data_path.is_dir():
        data_yaml = data_path / "data.yaml"
        if not data_yaml.exists():
            create_data_yaml(data_path, data_yaml)
    else:
        data_yaml = data_path
    
    if args.validate:
        if not args.weights:
            print("Error: --weights required for validation")
            return
        validate_model(Path(args.weights), data_yaml)
    else:
        train_model(
            data_yaml=data_yaml,
            model_size=args.model,
            epochs=args.epochs,
            batch_size=args.batch,
            img_size=args.imgsz,
            device=args.device,
            project=str(script_dir / "runs/train"),
            name="mamanet_actions"
        )
    
    print("\n📝 Next steps:")
    print("  1. Copy best.pt to weights/action/best.pt")
    print("  2. Test with: python scripts/test_model.py --weights weights/action/best.pt")


if __name__ == "__main__":
    main()
