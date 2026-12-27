"""
Transfer-learning training script for EcoScan AI 8-class Waste Classifier.

Expected dataset directory layout (ImageFolder format):
  ai_model/datasets/waste_8class/
    train/
      Dry Waste/
      Wet Waste/
      Paper Waste/
      Plastic Waste/
      Metal Waste/
      Glass Waste/
      E-Waste/
      Hazardous Waste/
    val/
      Dry Waste/
      ...

Run:
  python ai_model/train_classifier.py --data ai_model/datasets/waste_8class --epochs 15 --arch mobilenet_v3_large

Outputs:
  ai_model/models/best_waste_model.pt
  (Automatically detected and loaded by backend/app/services/classifier.py!)
"""

from __future__ import annotations

import argparse
from pathlib import Path

import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from torchvision import datasets, models, transforms


def build_model(arch: str, num_classes: int) -> nn.Module:
    if arch == "efficientnet_b0":
        model = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.DEFAULT)
        model.classifier[1] = nn.Linear(model.classifier[1].in_features, num_classes)
        return model
    model = models.mobilenet_v3_large(weights=models.MobileNet_V3_Large_Weights.DEFAULT)
    model.classifier[3] = nn.Linear(model.classifier[3].in_features, num_classes)
    return model


def train(data_dir: Path, output_path: Path, arch: str, epochs: int, batch_size: int, lr: float) -> None:
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[EcoScan Train] Using device: {device} | Arch: {arch}")

    train_tf = transforms.Compose(
        [
            transforms.RandomResizedCrop(224),
            transforms.RandomHorizontalFlip(),
            transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.15),
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
        ]
    )
    val_tf = transforms.Compose(
        [
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
        ]
    )

    train_ds = datasets.ImageFolder(str(data_dir / "train"), transform=train_tf)
    val_ds = datasets.ImageFolder(str(data_dir / "val"), transform=val_tf)
    classes = train_ds.classes
    print(f"[EcoScan Train] Found {len(classes)} classes: {classes}")
    print(f"[EcoScan Train] Train images: {len(train_ds)} | Val images: {len(val_ds)}")

    train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True, num_workers=2)
    val_loader = DataLoader(val_ds, batch_size=batch_size, shuffle=False, num_workers=2)

    model = build_model(arch, len(classes)).to(device)
    criterion = nn.CrossEntropyLoss(label_smoothing=0.05)
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs)

    best_acc = 0.0
    output_path.parent.mkdir(parents=True, exist_ok=True)

    for epoch in range(1, epochs + 1):
        model.train()
        running_loss = 0.0
        for imgs, labels in train_loader:
            imgs, labels = imgs.to(device), labels.to(device)
            optimizer.zero_grad()
            loss = criterion(model(imgs), labels)
            loss.backward()
            optimizer.step()
            running_loss += loss.item() * imgs.size(0)
        scheduler.step()

        model.eval()
        correct = 0
        total = 0
        with torch.no_grad():
            for imgs, labels in val_loader:
                imgs, labels = imgs.to(device), labels.to(device)
                preds = model(imgs).argmax(dim=1)
                correct += (preds == labels).sum().item()
                total += labels.size(0)

        val_acc = (correct / total) * 100.0 if total else 0.0
        avg_loss = running_loss / max(1, len(train_ds))
        print(f"Epoch {epoch:02d}/{epochs} | Train Loss: {avg_loss:.4f} | Val Acc: {val_acc:.2f}%")

        if val_acc >= best_acc:
            best_acc = val_acc
            torch.save(
                {
                    "arch": arch,
                    "classes": classes,
                    "state_dict": model.state_dict(),
                    "val_acc": best_acc,
                },
                str(output_path),
            )
            print(f"  -> Saved new best checkpoint to {output_path} ({best_acc:.2f}%)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Fine-tune EcoScan AI waste classifier.")
    parser.add_argument("--data", type=Path, required=True, help="Dataset root with train/ and val/ folders")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("ai_model/models/best_waste_model.pt"),
        help="Destination checkpoint path",
    )
    parser.add_argument("--arch", choices=["mobilenet_v3_large", "efficientnet_b0"], default="mobilenet_v3_large")
    parser.add_argument("--epochs", type=int, default=15)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--lr", type=float, default=3e-4)
    args = parser.parse_args()
    train(args.data, args.output, args.arch, args.epochs, args.batch_size, args.lr)


if __name__ == "__main__":
    main()
