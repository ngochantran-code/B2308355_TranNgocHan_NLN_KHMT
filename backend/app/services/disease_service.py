"""Dịch vụ truy vấn và quản lý dữ liệu bệnh hại lúa trong SQLite."""
import json
import re
import sqlite3
from typing import Any, Dict, List, Optional

from app.db.database import _insert_disease_record, get_connection, init_db
from app.db.seed_data import DISCLAIMER


def make_slug(text: str) -> str:
    return re.sub(r"\s+", "-", text.strip().lower())


def _hydrate_disease(conn: sqlite3.Connection, row: sqlite3.Row) -> Dict[str, Any]:
    disease_id = row["id"]

    details = [
        {"title": r["title"], "text": r["text"]}
        for r in conn.execute(
            "SELECT title, text FROM disease_details WHERE disease_id = ? ORDER BY sort_order, id",
            (disease_id,),
        ).fetchall()
    ]
    causes = [
        r["content"]
        for r in conn.execute(
            "SELECT content FROM disease_causes WHERE disease_id = ? ORDER BY sort_order, id",
            (disease_id,),
        ).fetchall()
    ]
    symptoms = [
        r["content"]
        for r in conn.execute(
            "SELECT content FROM disease_symptoms WHERE disease_id = ? ORDER BY sort_order, id",
            (disease_id,),
        ).fetchall()
    ]
    conditions = [
        r["content"]
        for r in conn.execute(
            "SELECT content FROM disease_conditions WHERE disease_id = ? ORDER BY sort_order, id",
            (disease_id,),
        ).fetchall()
    ]

    stage_rows = conn.execute(
        "SELECT id, name FROM disease_stages WHERE disease_id = ? ORDER BY sort_order, id",
        (disease_id,),
    ).fetchall()
    stages = []
    for s_row in stage_rows:
        actions = conn.execute(
            "SELECT action_type, content FROM disease_stage_actions WHERE stage_id = ? ORDER BY sort_order, id",
            (s_row["id"],),
        ).fetchall()
        stages.append(
            {
                "name": s_row["name"],
                "prevent": [a["content"] for a in actions if a["action_type"] == "prevent"],
                "treat": [a["content"] for a in actions if a["action_type"] == "treat"],
            }
        )

    images = [
        {"src": r["src"], "caption": r["caption"]}
        for r in conn.execute(
            "SELECT src, caption FROM disease_images WHERE disease_id = ? ORDER BY sort_order, id",
            (disease_id,),
        ).fetchall()
    ]

    raw_meta = row["meta_json"] if "meta_json" in row.keys() else "{}"
    try:
        meta = json.loads(raw_meta) if raw_meta else {}
    except Exception:
        meta = {}

    return {
        "id": disease_id,
        "key": row["key"],
        "slug": row["slug"],
        "icon": row["icon"],
        "name_vi": row["name_vi"],
        "scientific": row["scientific"],
        "summary": row["summary"],
        "short_cause": row["short_cause"],
        "short_symptoms": row["short_symptoms"],
        "short_treatment": row["short_treatment"],
        "show_on_home": bool(row["show_on_home"]),
        "display_order": row["display_order"],
        "meta": meta,
        "detail": details,
        "causes": causes,
        "symptoms": symptoms,
        "conditions": conditions,
        "stages": stages,
        "images": images,
        "disclaimer": DISCLAIMER,
    }


class DiseaseService:
    def ensure_initialized(self) -> None:
        init_db()

    def list_diseases(self, home_only: bool = False) -> List[Dict[str, Any]]:
        self.ensure_initialized()
        with get_connection() as conn:
            if home_only:
                rows = conn.execute(
                    "SELECT * FROM diseases WHERE show_on_home = 1 ORDER BY display_order, id"
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM diseases ORDER BY display_order, id"
                ).fetchall()
            return [_hydrate_disease(conn, row) for row in rows]

    def get_disease(self, identifier: str) -> Optional[Dict[str, Any]]:
        """Tìm bệnh theo slug (vd: 'blast') hoặc key (vd: 'Blast')."""
        self.ensure_initialized()
        clean = identifier.strip()
        slug = make_slug(clean)
        with get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM diseases WHERE slug = ? OR lower(key) = lower(?)",
                (slug, clean),
            ).fetchone()
            if row is None:
                return None
            return _hydrate_disease(conn, row)

    def get_disease_info_map(self) -> Dict[str, Dict[str, Any]]:
        """Trả về map đầy đủ thông tin bệnh học (tên khoa học, nguyên nhân, triệu chứng, điều kiện, 4 giai đoạn) dùng cho InferenceService."""
        self.ensure_initialized()
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM diseases ORDER BY display_order, id"
            ).fetchall()
            result: Dict[str, Dict[str, Any]] = {}
            for row in rows:
                full = _hydrate_disease(conn, row)
                result[row["key"]] = {
                    "slug": full["slug"],
                    "name_vi": full["name_vi"],
                    "scientific": full["scientific"],
                    "cause": full["short_cause"],
                    "symptoms": full["short_symptoms"],
                    "treatment": full["short_treatment"],
                    "causes": full["causes"],
                    "symptoms_list": full["symptoms"],
                    "conditions": full["conditions"],
                    "stages": full["stages"],
                }
            return result

    def create_disease(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        self.ensure_initialized()
        data = dict(payload)
        data["slug"] = data.get("slug") or make_slug(data["key"])
        with get_connection() as conn:
            disease_id = _insert_disease_record(conn, data)
            row = conn.execute("SELECT * FROM diseases WHERE id = ?", (disease_id,)).fetchone()
            return _hydrate_disease(conn, row)

    def update_disease(self, identifier: str, payload: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        self.ensure_initialized()
        clean = identifier.strip()
        slug = make_slug(clean)
        with get_connection() as conn:
            existing = conn.execute(
                "SELECT * FROM diseases WHERE slug = ? OR lower(key) = lower(?)",
                (slug, clean),
            ).fetchone()
            if existing is None:
                return None

            disease_id = existing["id"]
            new_key = payload.get("key", existing["key"])
            new_slug = payload.get("slug") or existing["slug"]

            existing_meta = existing["meta_json"] if "meta_json" in existing.keys() else "{}"
            meta_json_str = (
                json.dumps(payload["meta"], ensure_ascii=False)
                if "meta" in payload and payload["meta"] is not None
                else existing_meta
            )

            conn.execute(
                """
                UPDATE diseases
                SET key = ?, slug = ?, icon = ?, name_vi = ?, scientific = ?, summary = ?,
                    short_cause = ?, short_symptoms = ?, short_treatment = ?,
                    show_on_home = ?, display_order = ?, meta_json = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (
                    new_key,
                    new_slug,
                    payload.get("icon", existing["icon"]),
                    payload.get("name_vi", existing["name_vi"]),
                    payload.get("scientific", existing["scientific"]),
                    payload.get("summary", existing["summary"]),
                    payload.get("short_cause", existing["short_cause"]),
                    payload.get("short_symptoms", existing["short_symptoms"]),
                    payload.get("short_treatment", existing["short_treatment"]),
                    1 if payload.get("show_on_home", bool(existing["show_on_home"])) else 0,
                    int(payload.get("display_order", existing["display_order"])),
                    meta_json_str,
                    disease_id,
                ),
            )

            if "detail" in payload and payload["detail"] is not None:
                conn.execute("DELETE FROM disease_details WHERE disease_id = ?", (disease_id,))
                for idx, section in enumerate(payload["detail"]):
                    conn.execute(
                        "INSERT INTO disease_details (disease_id, title, text, sort_order) VALUES (?, ?, ?, ?)",
                        (disease_id, section["title"], section["text"], idx),
                    )

            if "causes" in payload and payload["causes"] is not None:
                conn.execute("DELETE FROM disease_causes WHERE disease_id = ?", (disease_id,))
                for idx, content in enumerate(payload["causes"]):
                    conn.execute(
                        "INSERT INTO disease_causes (disease_id, content, sort_order) VALUES (?, ?, ?)",
                        (disease_id, content, idx),
                    )

            if "symptoms" in payload and payload["symptoms"] is not None:
                conn.execute("DELETE FROM disease_symptoms WHERE disease_id = ?", (disease_id,))
                for idx, content in enumerate(payload["symptoms"]):
                    conn.execute(
                        "INSERT INTO disease_symptoms (disease_id, content, sort_order) VALUES (?, ?, ?)",
                        (disease_id, content, idx),
                    )

            if "conditions" in payload and payload["conditions"] is not None:
                conn.execute("DELETE FROM disease_conditions WHERE disease_id = ?", (disease_id,))
                for idx, content in enumerate(payload["conditions"]):
                    conn.execute(
                        "INSERT INTO disease_conditions (disease_id, content, sort_order) VALUES (?, ?, ?)",
                        (disease_id, content, idx),
                    )

            if "stages" in payload and payload["stages"] is not None:
                conn.execute("DELETE FROM disease_stages WHERE disease_id = ?", (disease_id,))
                for s_idx, stage in enumerate(payload["stages"]):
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

            if "images" in payload and payload["images"] is not None:
                conn.execute("DELETE FROM disease_images WHERE disease_id = ?", (disease_id,))
                for idx, img in enumerate(payload["images"]):
                    conn.execute(
                        "INSERT INTO disease_images (disease_id, src, caption, sort_order) VALUES (?, ?, ?, ?)",
                        (disease_id, img["src"], img.get("caption", ""), idx),
                    )

            row = conn.execute("SELECT * FROM diseases WHERE id = ?", (disease_id,)).fetchone()
            return _hydrate_disease(conn, row)

    def delete_disease(self, identifier: str) -> bool:
        self.ensure_initialized()
        clean = identifier.strip()
        slug = make_slug(clean)
        with get_connection() as conn:
            cursor = conn.execute(
                "DELETE FROM diseases WHERE slug = ? OR lower(key) = lower(?)",
                (slug, clean),
            )
            return cursor.rowcount > 0


disease_service = DiseaseService()
