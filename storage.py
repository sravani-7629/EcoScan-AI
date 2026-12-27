"""Optional Cloudinary cloud image storage with local filesystem fallback."""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import Tuple

from app.config import settings


class ImageStorageService:
    def __init__(self) -> None:
        self.cloudinary_enabled = False
        self.backend_name = "Local Disk"
        self._init_cloudinary()

    def _init_cloudinary(self) -> None:
        if (
            settings.CLOUDINARY_CLOUD_NAME
            and settings.CLOUDINARY_API_KEY
            and settings.CLOUDINARY_API_SECRET
        ):
            try:
                import cloudinary  # type: ignore

                cloudinary.config(
                    cloud_name=settings.CLOUDINARY_CLOUD_NAME,
                    api_key=settings.CLOUDINARY_API_KEY,
                    api_secret=settings.CLOUDINARY_API_SECRET,
                    secure=True,
                )
                self.cloudinary_enabled = True
                self.backend_name = "Cloudinary"
            except Exception as exc:
                print(f"[EcoScan Storage] Cloudinary init failed ({exc}). Using local disk.")

    def save_image(self, image_bytes: bytes, original_filename: str) -> Tuple[str, str]:
        """Persist uploaded image bytes and return (public_url, storage_backend)."""
        ext = Path(original_filename or "scan.jpg").suffix.lower()
        if ext not in {".jpg", ".jpeg", ".png", ".webp", ".bmp"}:
            ext = ".jpg"

        if self.cloudinary_enabled:
            try:
                import cloudinary.uploader  # type: ignore

                result = cloudinary.uploader.upload(
                    image_bytes,
                    folder="ecoscan_ai/scans",
                    public_id=f"scan_{uuid.uuid4().hex}",
                    resource_type="image",
                )
                return result["secure_url"], "Cloudinary"
            except Exception as exc:
                print(f"[EcoScan Storage] Cloudinary upload failed ({exc}). Saving locally.")

        filename = f"{uuid.uuid4().hex}{ext}"
        settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        dest = settings.UPLOAD_DIR / filename
        dest.write_bytes(image_bytes)
        return f"/uploads/{filename}", "Local Disk"
