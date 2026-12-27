"""
Unified database manager for EcoScan AI.

Supports:
1. MongoDB Atlas (via pymongo) when MONGODB_URI is configured.
2. Firebase Firestore (via firebase-admin) when FIREBASE_CREDENTIALS_PATH / JSON is configured.
3. Local SQLite persistence (database/ecoscan_local.db) as a zero-config local fallback
   so developers can run and test EcoScan AI immediately in VS Code.
"""

from __future__ import annotations

import json
import os
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_SQLITE_PATH = BASE_DIR / "ecoscan_local.db"


class DatabaseManager:
    def __init__(
        self,
        provider: str = "auto",
        mongodb_uri: str = "",
        mongodb_db_name: str = "ecoscan_ai",
        firebase_credentials_path: str = "",
        firebase_credentials_json: str = "",
        sqlite_path: Optional[Path] = None,
    ) -> None:
        self.requested_provider = (provider or "auto").lower()
        self.mongodb_uri = mongodb_uri.strip()
        self.mongodb_db_name = mongodb_db_name.strip() or "ecoscan_ai"
        self.firebase_credentials_path = firebase_credentials_path.strip()
        self.firebase_credentials_json = firebase_credentials_json.strip()
        self.sqlite_path = Path(sqlite_path) if sqlite_path else DEFAULT_SQLITE_PATH

        self.backend_name: str = "SQLite (Local)"
        self._mongo_db = None
        self._firestore_db = None

        self._initialize()

    def _initialize(self) -> None:
        if self.requested_provider in ("mongodb", "auto") and self.mongodb_uri:
            if self._init_mongodb():
                return

        if self.requested_provider in ("firebase", "firestore", "auto") and (
            self.firebase_credentials_path or self.firebase_credentials_json
        ):
            if self._init_firebase():
                return

        self._init_sqlite()

    def _init_mongodb(self) -> bool:
        try:
            from pymongo import MongoClient  # type: ignore

            client = MongoClient(self.mongodb_uri, serverSelectionTimeoutMS=5000)
            client.admin.command("ping")
            self._mongo_db = client[self.mongodb_db_name]
            self._mongo_db["scans"].create_index("created_at")
            self._mongo_db["scans"].create_index("waste_category")
            self._mongo_db["users"].create_index("email", unique=True)
            self.backend_name = "MongoDB Atlas"
            return True
        except Exception as exc:
            print(f"[EcoScan DB] MongoDB connection failed ({exc}). Falling back.")
            self._mongo_db = None
            return False

    def _init_firebase(self) -> bool:
        try:
            import firebase_admin  # type: ignore
            from firebase_admin import credentials, firestore  # type: ignore

            if not firebase_admin._apps:
                if self.firebase_credentials_json:
                    cred_dict = json.loads(self.firebase_credentials_json)
                    cred = credentials.Certificate(cred_dict)
                else:
                    cred = credentials.Certificate(self.firebase_credentials_path)
                firebase_admin.initialize_app(cred)
            self._firestore_db = firestore.client()
            self.backend_name = "Firebase Firestore"
            return True
        except Exception as exc:
            print(f"[EcoScan DB] Firebase initialization failed ({exc}). Falling back.")
            self._firestore_db = None
            return False

    def _init_sqlite(self) -> None:
        self.sqlite_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.sqlite_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS scans (
                    id TEXT PRIMARY KEY,
                    user_id TEXT,
                    image_url TEXT,
                    original_filename TEXT,
                    detected_material TEXT NOT NULL,
                    waste_category TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    identified INTEGER NOT NULL,
                    recyclable TEXT,
                    bin_name TEXT,
                    bin_color TEXT,
                    recycling_info TEXT,
                    disposal_instructions TEXT,
                    eco_tip TEXT,
                    top_predictions TEXT,
                    model_name TEXT,
                    scan_ms INTEGER,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS contact_messages (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL,
                    subject TEXT,
                    message TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    role TEXT DEFAULT 'user',
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.commit()
        self.backend_name = "SQLite (Local)"

    # ------------------------------------------------------------------
    # Scan CRUD Operations
    # ------------------------------------------------------------------
    def save_scan(self, record: Dict[str, Any]) -> Dict[str, Any]:
        doc = dict(record)
        doc.setdefault("id", str(uuid.uuid4()))
        doc.setdefault("created_at", datetime.now(timezone.utc).isoformat())

        if self._mongo_db is not None:
            mongo_doc = dict(doc)
            mongo_doc["_id"] = doc["id"]
            self._mongo_db["scans"].insert_one(mongo_doc)
            return doc

        if self._firestore_db is not None:
            self._firestore_db.collection("scans").document(doc["id"]).set(doc)
            return doc

        with sqlite3.connect(self.sqlite_path) as conn:
            conn.execute(
                """
                INSERT INTO scans (
                    id, user_id, image_url, original_filename, detected_material,
                    waste_category, confidence, identified, recyclable, bin_name,
                    bin_color, recycling_info, disposal_instructions, eco_tip,
                    top_predictions, model_name, scan_ms, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    doc["id"],
                    doc.get("user_id"),
                    doc.get("image_url"),
                    doc.get("original_filename"),
                    doc.get("detected_material", "Unknown"),
                    doc.get("waste_category", "Unknown"),
                    float(doc.get("confidence", 0.0)),
                    1 if doc.get("identified", False) else 0,
                    doc.get("recyclable"),
                    doc.get("bin_name"),
                    doc.get("bin_color"),
                    doc.get("recycling_info"),
                    json.dumps(doc.get("disposal_instructions", [])),
                    doc.get("eco_tip"),
                    json.dumps(doc.get("top_predictions", [])),
                    doc.get("model_name"),
                    doc.get("scan_ms"),
                    doc["created_at"],
                ),
            )
            conn.commit()
        return doc

    def list_scans(self, limit: int = 50, category: Optional[str] = None) -> List[Dict[str, Any]]:
        limit = max(1, min(int(limit), 500))

        if self._mongo_db is not None:
            query = {"waste_category": category} if category and category != "All" else {}
            cursor = self._mongo_db["scans"].find(query, {"_id": 0}).sort("created_at", -1).limit(limit)
            return list(cursor)

        if self._firestore_db is not None:
            ref = self._firestore_db.collection("scans")
            if category and category != "All":
                ref = ref.where("waste_category", "==", category)
            docs = ref.stream()
            items = [d.to_dict() for d in docs]
            items.sort(key=lambda x: x.get("created_at", ""), reverse=True)
            return items[:limit]

        with sqlite3.connect(self.sqlite_path) as conn:
            conn.row_factory = sqlite3.Row
            if category and category != "All":
                rows = conn.execute(
                    "SELECT * FROM scans WHERE waste_category = ? ORDER BY created_at DESC LIMIT ?",
                    (category, limit),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM scans ORDER BY created_at DESC LIMIT ?", (limit,)
                ).fetchall()
        return [self._row_to_scan(r) for r in rows]

    def get_scan(self, scan_id: str) -> Optional[Dict[str, Any]]:
        if self._mongo_db is not None:
            return self._mongo_db["scans"].find_one({"id": scan_id}, {"_id": 0})

        if self._firestore_db is not None:
            snap = self._firestore_db.collection("scans").document(scan_id).get()
            return snap.to_dict() if snap.exists else None

        with sqlite3.connect(self.sqlite_path) as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute("SELECT * FROM scans WHERE id = ?", (scan_id,)).fetchone()
        return self._row_to_scan(row) if row else None

    def delete_scan(self, scan_id: str) -> bool:
        if self._mongo_db is not None:
            res = self._mongo_db["scans"].delete_one({"id": scan_id})
            return res.deleted_count > 0

        if self._firestore_db is not None:
            ref = self._firestore_db.collection("scans").document(scan_id)
            if not ref.get().exists:
                return False
            ref.delete()
            return True

        with sqlite3.connect(self.sqlite_path) as conn:
            cur = conn.execute("DELETE FROM scans WHERE id = ?", (scan_id,))
            conn.commit()
            return cur.rowcount > 0

    # ------------------------------------------------------------------
    # Contact Messages Operations
    # ------------------------------------------------------------------
    def save_contact_message(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        doc = {
            "id": str(uuid.uuid4()),
            "name": payload["name"].strip(),
            "email": payload["email"].strip(),
            "subject": (payload.get("subject") or "General Inquiry").strip(),
            "message": payload["message"].strip(),
            "created_at": datetime.now(timezone.utc).isoformat(),
        }

        if self._mongo_db is not None:
            mongo_doc = dict(doc)
            mongo_doc["_id"] = doc["id"]
            self._mongo_db["contact_messages"].insert_one(mongo_doc)
            return doc

        if self._firestore_db is not None:
            self._firestore_db.collection("contact_messages").document(doc["id"]).set(doc)
            return doc

        with sqlite3.connect(self.sqlite_path) as conn:
            conn.execute(
                """
                INSERT INTO contact_messages (id, name, email, subject, message, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (doc["id"], doc["name"], doc["email"], doc["subject"], doc["message"], doc["created_at"]),
            )
            conn.commit()
        return doc

    def list_contact_messages(self, limit: int = 100) -> List[Dict[str, Any]]:
        if self._mongo_db is not None:
            return list(
                self._mongo_db["contact_messages"].find({}, {"_id": 0}).sort("created_at", -1).limit(limit)
            )

        if self._firestore_db is not None:
            items = [d.to_dict() for d in self._firestore_db.collection("contact_messages").stream()]
            items.sort(key=lambda x: x.get("created_at", ""), reverse=True)
            return items[:limit]

        with sqlite3.connect(self.sqlite_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT * FROM contact_messages ORDER BY created_at DESC LIMIT ?", (limit,)
            ).fetchall()
        return [dict(r) for r in rows]

    @staticmethod
    def _row_to_scan(row: sqlite3.Row) -> Dict[str, Any]:
        d = dict(row)
        d["identified"] = bool(d.get("identified", 0))
        d["disposal_instructions"] = json.loads(d["disposal_instructions"]) if d.get("disposal_instructions") else []
        d["top_predictions"] = json.loads(d["top_predictions"]) if d.get("top_predictions") else []
        return d
