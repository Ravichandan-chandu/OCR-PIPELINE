import os
import sqlite3
from typing import Dict, Any


def init_db(db_path: str) -> sqlite3.Connection:
    """
    Initialize (or open) the SQLite database and create the documents table if needed.
    """
    os.makedirs(os.path.dirname(db_path), exist_ok=True)

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_file TEXT NOT NULL,
            processed_at TEXT NOT NULL,
            filtered_text TEXT,
            json_path TEXT NOT NULL
        )
        """
    )

    conn.commit()
    return conn


def insert_document(conn: sqlite3.Connection, doc: Dict[str, Any], json_path: str) -> None:
    """
    Insert one processed document into the DB.
    Safe against missing/None OCR payloads.
    """
    metadata = doc.get("metadata") or {}
    ocr = doc.get("ocr") or {}

    source_file = metadata.get("source_file", "")
    processed_at = metadata.get("processed_at", "")

    filtered_text = ""
    if isinstance(ocr, dict):
        filtered_text = ocr.get("filtered_text", "") or ""

    cur = conn.cursor()
    cur.execute(
        "INSERT INTO documents (source_file, processed_at, filtered_text, json_path) VALUES (?, ?, ?, ?)",
        (source_file, processed_at, filtered_text, json_path),
    )
    conn.commit()
