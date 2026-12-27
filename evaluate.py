"""
Evaluate a trained EcoScan AI PyTorch checkpoint on a validation/test ImageFolder.

Usage:
  python ai_model/evaluate.py --weights ai_model/models/best_waste_model.pt --data ai_model/datasets/waste_8class/val
"""

from __future__ import annotations

import argparse
from pathlib import Path

import torch
from sklearn.metrics import classification_report, confusion_matrix
from torch.utils.data import DataLoader
from torchvision import datasets, models, transforms


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--weights", type=Path, required=True)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--batch-size", type=int, default=32)
    args = parser.parse_args()

    ckpt = torch.load(str(args.weights), map_location="cpu")
    classes = ckpt["classes"]
    arch = ckpt.get("arch", "mobilenet_v3_large")

    if arch == "efficientnet_b0":
        model = models.efficientnet_b0(weights=None)
        model.classifier[1] = torch.nn.Linear(model.classifier[1].in_features, len(classes))
    else:
        model = models.mobilenet_v3_large(weights=None)
        model.classifier[3] = torch.nn.Linear(model.classifier[3].in_features, len(classes))

    model.load_state_dict(ckpt["state_dict"])
    model.eval()

    tf = transforms.Compose(
        [
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
        ]
    )
    ds = datasets.ImageFolder(str(args.data), transform=tf)
    loader = DataLoader(ds, batch_size=args.batch_size, shuffle=False)

    y_true, y_pred = [], []
    with torch.no_grad():
        for imgs, labels in loader:
            preds = model(imgs).argmax(dim=1)
            y_true.extend(labels.tolist())
            y_pred.extend(preds.tolist())

    print("=== Classification Report ===")
    print(classification_report(y_true, y_pred, target_names=classes))
    print("=== Confusion Matrix ===")
    print(confusion_matrix(y_true, y_pred))


if __name__ == "__main__":
    main()
