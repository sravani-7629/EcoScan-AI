"""Automated integration tests for EcoScan AI FastAPI backend."""

from __future__ import annotations

import io
import sys
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image, ImageDraw

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from main import app  # noqa: E402

client = TestClient(app)


def _make_blank_png() -> bytes:
    img = Image.new("RGB", (224, 224), color=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _make_patterned_png() -> bytes:
    img = Image.new("RGB", (256, 256), color=(240, 240, 240))
    draw = ImageDraw.Draw(img)
    # Draw a banana-like curved yellow shape with rich edges
    draw.arc([40, 60, 220, 210], start=20, end=200, fill=(235, 200, 35), width=36)
    draw.rectangle([118, 128, 134, 150], fill=(90, 60, 25))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_health_endpoint():
    res = client.get("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["model_loaded"] is True
    assert "database_backend" in body


def test_categories_endpoint_returns_8_streams():
    res = client.get("/api/categories")
    assert res.status_code == 200
    body = res.json()
    assert body["count"] == 8
    names = {c["name"] for c in body["categories"]}
    expected = {
        "Dry Waste",
        "Wet Waste",
        "Paper Waste",
        "Plastic Waste",
        "Metal Waste",
        "Glass Waste",
        "E-Waste",
        "Hazardous Waste",
    }
    assert names == expected


def test_blank_image_returns_unable_to_identify():
    blank_bytes = _make_blank_png()
    res = client.post("/api/scan", files={"file": ("blank.png", blank_bytes, "image/png")})
    assert res.status_code == 200
    body = res.json()
    assert body["identified"] is False
    assert body["waste_category"] == "Unknown"
    assert "Unable to identify" in body["detected_material"]
    # Clean up test record
    client.delete(f"/api/history/{body['id']}")


def test_scan_history_stats_and_delete_lifecycle():
    img_bytes = _make_patterned_png()
    scan_res = client.post("/api/scan", files={"file": ("test_item.png", img_bytes, "image/png")})
    assert scan_res.status_code == 200
    scan = scan_res.json()
    scan_id = scan["id"]
    assert "confidence" in scan
    assert "bin_name" in scan
    assert len(scan["disposal_instructions"]) >= 1

    # Retrieve history
    hist_res = client.get("/api/history?limit=10")
    assert hist_res.status_code == 200
    ids = [s["id"] for s in hist_res.json()["scans"]]
    assert scan_id in ids

    # Retrieve single scan
    detail_res = client.get(f"/api/history/{scan_id}")
    assert detail_res.status_code == 200
    assert detail_res.json()["id"] == scan_id

    # Stats endpoint
    stats_res = client.get("/api/stats")
    assert stats_res.status_code == 200
    assert stats_res.json()["total_scans"] >= 1

    # Delete test scan
    del_res = client.delete(f"/api/history/{scan_id}")
    assert del_res.status_code == 200
    assert del_res.json()["deleted"] is True


def test_contact_submission():
    res = client.post(
        "/api/contact",
        json={
            "name": "Eco Tester",
            "email": "tester@example.com",
            "subject": "Integration Check",
            "message": "Testing contact persistence.",
        },
    )
    assert res.status_code == 200
    assert res.json()["status"] == "received"


def test_invalid_file_type_rejected():
    res = client.post("/api/scan", files={"file": ("notes.txt", b"hello world", "text/plain")})
    assert res.status_code == 400
