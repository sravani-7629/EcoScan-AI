"""
Real AI Waste Identification Engine for EcoScan AI.

Zero random outputs. Zero hardcoded predictions.
Supports a 3-tier deep learning architecture:
  1. Custom fine-tuned YOLOv8 object detector (ai_model/models/best.pt)
  2. Custom fine-tuned PyTorch 8-class waste classifier (ai_model/models/best_waste_model.pt)
  3. Pretrained Torchvision MobileNetV3-Large (ImageNet-1k) mapped to 8 waste categories
     via backend/app/waste_knowledge.py — works out of the box on real photos!
"""

from __future__ import annotations

import io
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

from app.config import settings
from app.waste_knowledge import (
    UNKNOWN_INFO,
    format_material_name,
    get_category_details,
    map_label_to_category,
)

UNABLE_MESSAGE = "Unable to identify – Please scan again"


class WasteClassifier:
    def __init__(self, model_dir: Optional[Path] = None, confidence_threshold: Optional[float] = None) -> None:
        self.model_dir = Path(model_dir) if model_dir else settings.MODEL_DIR
        self.confidence_threshold = (
            float(confidence_threshold) if confidence_threshold is not None else settings.CONFIDENCE_THRESHOLD
        )

        self.model_tier: str = "Uninitialized"
        self.model_name: str = "None"
        self.model_loaded: bool = False
        self.load_error: Optional[str] = None

        self._yolo_model = None
        self._torch_model = None
        self._torch_transforms = None
        self._torch_categories: List[str] = []

        self._load_best_available_model()

    def _load_best_available_model(self) -> None:
        yolo_weights = self.model_dir / "best.pt"
        custom_cls_weights = self.model_dir / "best_waste_model.pt"

        # Tier 1: Custom fine-tuned YOLOv8 detector
        if yolo_weights.exists():
            try:
                from ultralytics import YOLO  # type: ignore

                self._yolo_model = YOLO(str(yolo_weights))
                self.model_tier = "Tier 1 – Custom YOLOv8 Detector"
                self.model_name = f"YOLOv8 ({yolo_weights.name})"
                self.model_loaded = True
                return
            except Exception as exc:
                self.load_error = f"YOLOv8 load failed: {exc}"

        # Tier 2: Custom fine-tuned PyTorch 8-class waste classifier
        if custom_cls_weights.exists():
            if self._load_custom_pytorch(custom_cls_weights):
                return

        # Tier 3: Pretrained Torchvision MobileNetV3-Large (ImageNet-1k)
        self._load_pretrained_mobilenet()

    def _load_custom_pytorch(self, weights_path: Path) -> bool:
        try:
            import torch
            from torchvision import models, transforms

            checkpoint = torch.load(str(weights_path), map_location="cpu")
            classes = checkpoint.get("classes")
            arch = checkpoint.get("arch", "mobilenet_v3_large")
            if not classes:
                return False

            if arch == "efficientnet_b0":
                model = models.efficientnet_b0(weights=None)
                model.classifier[1] = torch.nn.Linear(model.classifier[1].in_features, len(classes))
            else:
                model = models.mobilenet_v3_large(weights=None)
                model.classifier[3] = torch.nn.Linear(model.classifier[3].in_features, len(classes))

            state_dict = checkpoint.get("state_dict", checkpoint)
            model.load_state_dict(state_dict)
            model.eval()

            self._torch_model = model
            self._torch_categories = list(classes)
            self._torch_transforms = transforms.Compose(
                [
                    transforms.Resize((224, 224)),
                    transforms.ToTensor(),
                    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
                ]
            )
            self.model_tier = "Tier 2 – Fine-Tuned Waste Classifier"
            self.model_name = f"Custom {arch} ({weights_path.name})"
            self.model_loaded = True
            return True
        except Exception as exc:
            self.load_error = f"Custom PyTorch model load failed: {exc}"
            return False

    def _load_pretrained_mobilenet(self) -> None:
        try:
            import torch  # noqa: F401
            from torchvision.models import MobileNet_V3_Large_Weights, mobilenet_v3_large

            weights = MobileNet_V3_Large_Weights.DEFAULT
            model = mobilenet_v3_large(weights=weights)
            model.eval()

            self._torch_model = model
            self._torch_transforms = weights.transforms()
            self._torch_categories = list(weights.meta.get("categories", []))
            self.model_tier = "Tier 3 – Pretrained Deep Vision"
            self.model_name = "MobileNetV3-Large (ImageNet-1k)"
            self.model_loaded = True
            self.load_error = None
        except Exception as exc:
            self.model_tier = "Unavailable"
            self.model_name = "Model not loaded"
            self.model_loaded = False
            self.load_error = str(exc)

    def preprocess_image(self, image_bytes: bytes) -> Image.Image:
        if not image_bytes:
            raise ValueError("Uploaded file is empty.")
        try:
            pil_img = Image.open(io.BytesIO(image_bytes))
            pil_img = ImageOps.exif_transpose(pil_img)
            pil_img = pil_img.convert("RGB")
            return pil_img
        except (UnidentifiedImageError, OSError) as exc:
            raise ValueError("Invalid or corrupted image file. Please upload JPG, PNG, or WEBP.") from exc

    @staticmethod
    def _assess_image_quality(pil_img: Image.Image) -> Tuple[bool, Optional[str]]:
        width, height = pil_img.size
        if width < 32 or height < 32:
            return False, "Image resolution is too low"

        # Convert to luminance grayscale using pure NumPy (avoids external cv2 shadowing issues)
        gray = np.array(pil_img.convert("L"), dtype=np.float64)

        # Reject solid-color / completely blank frames
        if float(np.std(gray)) < 4.5:
            return False, "Image appears blank or uniform"

        # Reject extreme blur via discrete 2D Laplacian variance
        if min(width, height) >= 120:
            lap = (
                -4.0 * gray[1:-1, 1:-1]
                + gray[:-2, 1:-1]
                + gray[2:, 1:-1]
                + gray[1:-1, :-2]
                + gray[1:-1, 2:]
            )
            lap_var = float(lap.var())
            if lap_var < 6.0:
                return False, "Image is too blurry"

        return True, None

    def _run_yolo(self, pil_img: Image.Image) -> List[Dict[str, Any]]:
        results = self._yolo_model.predict(source=pil_img, conf=0.1, verbose=False)
        predictions: List[Dict[str, Any]] = []
        if not results:
            return predictions
        res = results[0]
        names = res.names
        if res.boxes is not None and len(res.boxes) > 0:
            sorted_boxes = sorted(
                res.boxes, key=lambda b: float(b.conf[0]), reverse=True
            )
            for box in sorted_boxes[:5]:
                cls_id = int(box.cls[0])
                conf = float(box.conf[0])
                label = str(names.get(cls_id, cls_id))
                predictions.append(
                    {
                        "label": format_material_name(label),
                        "category": map_label_to_category(label),
                        "confidence": round(conf * 100.0, 2),
                        "raw_conf": conf,
                    }
                )
        return predictions

    def _run_torch(self, pil_img: Image.Image) -> List[Dict[str, Any]]:
        import torch

        tensor = self._torch_transforms(pil_img).unsqueeze(0)
        with torch.no_grad():
            logits = self._torch_model(tensor)[0]
            probs = torch.nn.functional.softmax(logits, dim=0)
            k = min(5, probs.shape[0])
            top_probs, top_indices = torch.topk(probs, k)

        predictions: List[Dict[str, Any]] = []
        for prob, idx in zip(top_probs.tolist(), top_indices.tolist()):
            raw_label = self._torch_categories[idx] if idx < len(self._torch_categories) else f"class_{idx}"
            predictions.append(
                {
                    "label": format_material_name(raw_label),
                    "category": map_label_to_category(raw_label),
                    "confidence": round(prob * 100.0, 2),
                    "raw_conf": float(prob),
                }
            )
        return predictions

    def predict(self, image_bytes: bytes) -> Dict[str, Any]:
        if not self.model_loaded:
            raise RuntimeError(
                f"AI model is not loaded ({self.load_error or 'missing dependencies'}). "
                "Install torch & torchvision or place trained weights in ai_model/models/."
            )

        start = time.perf_counter()
        pil_img = self.preprocess_image(image_bytes)
        is_usable, quality_issue = self._assess_image_quality(pil_img)

        if not is_usable:
            elapsed_ms = int((time.perf_counter() - start) * 1000)
            return {
                "detected_material": UNABLE_MESSAGE,
                "waste_category": "Unknown",
                "confidence": 0.0,
                "identified": False,
                "recyclable": UNKNOWN_INFO["recyclable"],
                "bin_name": UNKNOWN_INFO["bin_name"],
                "bin_color": UNKNOWN_INFO["bin_color"],
                "recycling_info": f"{quality_issue}. {UNKNOWN_INFO['recycling_info']}",
                "disposal_instructions": UNKNOWN_INFO["disposal_instructions"],
                "eco_tip": UNKNOWN_INFO["eco_tip"],
                "top_predictions": [],
                "model_name": self.model_name,
                "scan_ms": elapsed_ms,
            }

        raw_preds = self._run_yolo(pil_img) if self._yolo_model is not None else self._run_torch(pil_img)
        elapsed_ms = int((time.perf_counter() - start) * 1000)

        top_predictions = [
            {
                "label": p["label"],
                "category": p["category"],
                "confidence": p["confidence"],
            }
            for p in raw_preds[:3]
        ]

        if not raw_preds or raw_preds[0]["raw_conf"] < self.confidence_threshold:
            top_pct = raw_preds[0]["confidence"] if raw_preds else 0.0
            return {
                "detected_material": UNABLE_MESSAGE,
                "waste_category": "Unknown",
                "confidence": round(float(top_pct), 2),
                "identified": False,
                "recyclable": UNKNOWN_INFO["recyclable"],
                "bin_name": UNKNOWN_INFO["bin_name"],
                "bin_color": UNKNOWN_INFO["bin_color"],
                "recycling_info": UNKNOWN_INFO["recycling_info"],
                "disposal_instructions": UNKNOWN_INFO["disposal_instructions"],
                "eco_tip": UNKNOWN_INFO["eco_tip"],
                "top_predictions": top_predictions,
                "model_name": self.model_name,
                "scan_ms": elapsed_ms,
            }

        best = raw_preds[0]
        cat_info = get_category_details(best["category"])
        return {
            "detected_material": best["label"],
            "waste_category": best["category"],
            "confidence": round(float(best["confidence"]), 2),
            "identified": True,
            "recyclable": cat_info["recyclable"],
            "bin_name": cat_info["bin_name"],
            "bin_color": cat_info["bin_color"],
            "recycling_info": cat_info["recycling_info"],
            "disposal_instructions": cat_info["disposal_instructions"],
            "eco_tip": cat_info["eco_tip"],
            "top_predictions": top_predictions,
            "model_name": self.model_name,
            "scan_ms": elapsed_ms,
        }
