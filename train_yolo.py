"""
Fine-tune Ultralytics YOLOv8 for multi-object waste detection (e.g. TACO / Roboflow Waste dataset).

Prerequisites:
  pip install ultralytics

Usage:
  python ai_model/train_yolo.py --data ai_model/datasets/waste_yolo/data.yaml --epochs 50

After training finishes, copy the best weights to:
  ai_model/models/best.pt
The EcoScan AI FastAPI backend automatically prioritizes Tier 1 (YOLOv8) when best.pt exists.
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description="Train YOLOv8 waste object detector.")
    parser.add_argument("--data", type=str, required=True, help="Path to YOLO data.yaml")
    parser.add_argument("--base-model", type=str, default="yolov8n.pt", help="Pretrained YOLO base checkpoint")
    parser.add_argument("--epochs", type=int, default=50)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--batch", type=int, default=16)
    parser.add_argument("--dest", type=Path, default=Path("ai_model/models/best.pt"))
    args = parser.parse_args()

    from ultralytics import YOLO  # type: ignore

    model = YOLO(args.base_model)
    results = model.train(
        data=args.data,
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        project="runs/ecoscan_yolo",
        name="waste_detector",
    )
    best_path = Path(results.save_dir) / "weights" / "best.pt"
    if best_path.exists():
        args.dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(best_path, args.dest)
        print(f"[EcoScan YOLO] Copied best weights to {args.dest}")


if __name__ == "__main__":
    main()
