"""Quản lý kết nối và khởi tạo lược đồ cơ sở dữ liệu SQLite cho RiceSense."""
from contextlib import contextmanager
import json
import logging
import sqlite3
from pathlib import Path
from typing import Iterator

from app.core.config import settings

logger = logging.getLogger(__name__)

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS diseases (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    key TEXT NOT NULL UNIQUE,
    slug TEXT NOT NULL UNIQUE,
    icon TEXT NOT NULL DEFAULT '🌾',
    name_vi TEXT NOT NULL,
    scientific TEXT NOT NULL,
    summary TEXT NOT NULL,
    short_cause TEXT NOT NULL DEFAULT '',
    short_symptoms TEXT NOT NULL DEFAULT '',
    short_treatment TEXT NOT NULL DEFAULT '',
    show_on_home INTEGER NOT NULL DEFAULT 1,
    display_order INTEGER NOT NULL DEFAULT 0,
    meta_json TEXT NOT NULL DEFAULT '{}',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS disease_details (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    disease_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    text TEXT NOT NULL,
    sort_order INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (disease_id) REFERENCES diseases(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS disease_causes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    disease_id INTEGER NOT NULL,
    content TEXT NOT NULL,
    sort_order INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (disease_id) REFERENCES diseases(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS disease_symptoms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    disease_id INTEGER NOT NULL,
    content TEXT NOT NULL,
    sort_order INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (disease_id) REFERENCES diseases(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS disease_conditions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    disease_id INTEGER NOT NULL,
    content TEXT NOT NULL,
    sort_order INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (disease_id) REFERENCES diseases(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS disease_stages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    disease_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    sort_order INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (disease_id) REFERENCES diseases(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS disease_stage_actions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stage_id INTEGER NOT NULL,
    action_type TEXT NOT NULL CHECK (action_type IN ('prevent', 'treat')),
    content TEXT NOT NULL,
    sort_order INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (stage_id) REFERENCES disease_stages(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS disease_images (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    disease_id INTEGER NOT NULL,
    src TEXT NOT NULL,
    caption TEXT NOT NULL DEFAULT '',
    sort_order INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (disease_id) REFERENCES diseases(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_diseases_slug ON diseases(slug);
CREATE INDEX IF NOT EXISTS idx_diseases_key ON diseases(key);
CREATE INDEX IF NOT EXISTS idx_disease_details_did ON disease_details(disease_id);
CREATE INDEX IF NOT EXISTS idx_disease_causes_did ON disease_causes(disease_id);
CREATE INDEX IF NOT EXISTS idx_disease_symptoms_did ON disease_symptoms(disease_id);
CREATE INDEX IF NOT EXISTS idx_disease_conditions_did ON disease_conditions(disease_id);
CREATE INDEX IF NOT EXISTS idx_disease_stages_did ON disease_stages(disease_id);
CREATE INDEX IF NOT EXISTS idx_disease_stage_actions_sid ON disease_stage_actions(stage_id);
CREATE INDEX IF NOT EXISTS idx_disease_images_did ON disease_images(disease_id);
"""


def _ensure_parent_dir(db_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)


@contextmanager
def get_connection(db_path: Path | None = None) -> Iterator[sqlite3.Connection]:
    """Mở kết nối SQLite đã bật khóa ngoại và trả về dòng dạng sqlite3.Row."""
    target = db_path or settings.DATABASE_PATH
    _ensure_parent_dir(target)
    conn = sqlite3.connect(str(target))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: Path | None = None) -> None:
    """Tạo toàn bộ bảng nếu chưa tồn tại và nạp dữ liệu bệnh ban đầu nếu bảng đang rỗng."""
    from app.db.seed_data import INITIAL_DISEASES

    target = db_path or settings.DATABASE_PATH
    with get_connection(target) as conn:
        conn.executescript(SCHEMA_SQL)
        cols = {r["name"] for r in conn.execute("PRAGMA table_info(diseases)").fetchall()}
        if "meta_json" not in cols:
            conn.execute("ALTER TABLE diseases ADD COLUMN meta_json TEXT NOT NULL DEFAULT '{}'")
        count = conn.execute("SELECT COUNT(*) FROM diseases").fetchone()[0]
        if count == 0:
            logger.info("Đang nạp dữ liệu %d bệnh lúa vào cơ sở dữ liệu '%s'...", len(INITIAL_DISEASES), target)
            for item in INITIAL_DISEASES:
                _insert_disease_record(conn, item)
            logger.info("Nạp dữ liệu bệnh lúa hoàn tất.")


def _insert_disease_record(conn: sqlite3.Connection, item: dict) -> int:
    meta_str = json.dumps(item.get("meta", {}), ensure_ascii=False)
    cursor = conn.execute(
        """
        INSERT INTO diseases (
            key, slug, icon, name_vi, scientific, summary,
            short_cause, short_symptoms, short_treatment,
            show_on_home, display_order, meta_json
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            item["key"],
            item["slug"],
            item.get("icon", "🌾"),
            item["name_vi"],
            item["scientific"],
            item["summary"],
            item.get("short_cause", ""),
            item.get("short_symptoms", ""),
            item.get("short_treatment", ""),
            1 if item.get("show_on_home", True) else 0,
            int(item.get("display_order", 0)),
            meta_str,
        ),
    )
    disease_id = int(cursor.lastrowid or 0)

    for idx, section in enumerate(item.get("detail", [])):
        conn.execute(
            "INSERT INTO disease_details (disease_id, title, text, sort_order) VALUES (?, ?, ?, ?)",
            (disease_id, section["title"], section["text"], idx),
        )

    for idx, cause in enumerate(item.get("causes", [])):
        conn.execute(
            "INSERT INTO disease_causes (disease_id, content, sort_order) VALUES (?, ?, ?)",
            (disease_id, cause, idx),
        )

    for idx, symptom in enumerate(item.get("symptoms", [])):
        conn.execute(
            "INSERT INTO disease_symptoms (disease_id, content, sort_order) VALUES (?, ?, ?)",
            (disease_id, symptom, idx),
        )

    for idx, condition in enumerate(item.get("conditions", [])):
        conn.execute(
            "INSERT INTO disease_conditions (disease_id, content, sort_order) VALUES (?, ?, ?)",
            (disease_id, condition, idx),
        )

    for s_idx, stage in enumerate(item.get("stages", [])):
        s_cur = conn.execute(
            "INSERT INTO disease_stages (disease_id, name, sort_order) VALUES (?, ?, ?)",
            (disease_id, stage["name"], s_idx),
        )
        stage_id = int(s_cur.lastrowid or 0)
        for p_idx, text in enumerate(stage.get("prevent", [])):
            conn.execute(
                "INSERT INTO disease_stage_actions (stage_id, action_type, content, sort_order) VALUES (?, 'prevent', ?, ?)",
                (stage_id, text, p_idx),
            )
        for t_idx, text in enumerate(stage.get("treat", [])):
            conn.execute(
                "INSERT INTO disease_stage_actions (stage_id, action_type, content, sort_order) VALUES (?, 'treat', ?, ?)",
                (stage_id, text, t_idx),
            )

    for idx, img in enumerate(item.get("images", [])):
        conn.execute(
            "INSERT INTO disease_images (disease_id, src, caption, sort_order) VALUES (?, ?, ?, ?)",
            (disease_id, img["src"], img.get("caption", ""), idx),
        )

    return disease_id
