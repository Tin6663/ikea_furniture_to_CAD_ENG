"""
IKEA parts library local database docking module
Responsibilities：Retrieve parts from SQLite database that match design intent，Fictional data is strictly prohibited
All returned parts must come from real records in the database
"""

import sqlite3
import json
import logging
from typing import List, Optional, Dict, Any
from models.part_model import IKEAPart, PartCategory
from config.api_config import DB_PATH

logger = logging.getLogger(__name__)


class IKEAPartClient:
    """
    IKEA parts database access client
    All part data comes from local SQLite database（ikea_parts.db）
    Part data may not be generated or supplemented from any other source
    """

    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self._verify_db()

    def _verify_db(self):
        """Verify that the database file exists and is accessible"""
        try:
            conn = sqlite3.connect(self.db_path)
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) FROM ikea_parts")
            count = cur.fetchone()[0]
            conn.close()
            logger.info(f"Parts database loaded successfully，common {count} records")
        except Exception as e:
            raise RuntimeError(
                f"Unable to access parts database {self.db_path}，Please run first data/init_db.py\nmistake: {e}"
            )

    def _row_to_part(self, row: sqlite3.Row) -> IKEAPart:
        """Convert database rows to IKEAPart objects"""
        d = dict(row)
        # Will part_category String mapped to enum
        category_map = {
            "sheet metal parts": PartCategory.PANEL,
            "Structural parts": PartCategory.STRUCTURAL,
            "Connector": PartCategory.CONNECTOR,
            "Functional parts": PartCategory.FUNCTIONAL,
            "Auxiliary materials": PartCategory.AUXILIARY,
        }
        cat = category_map.get(d.get("part_category", ""), PartCategory.PANEL)

        return IKEAPart(
            part_id=d["part_id"],
            ikea_article_number=d["ikea_article_number"],
            part_name=d["part_name"],
            part_name_en=d.get("part_name_en", ""),
            part_category=cat,
            description=d.get("description", ""),
            length_cm=d.get("length_cm"),
            width_cm=d.get("width_cm"),
            height_cm=d.get("height_cm"),
            thickness_cm=d.get("thickness_cm"),
            max_load_kg=d.get("max_load_kg"),
            material=d["material"],
            color=d.get("color", ""),
            surface_treatment=d.get("surface_treatment", ""),
            compatible_thickness_mm=d.get("compatible_thickness_mm"),
            install_method=d.get("install_method", ""),
            price_cny=d.get("price_cny"),
            ikea_url=d.get("ikea_url", ""),
            is_available=bool(d.get("is_available", 1)),
            adjustable=bool(d.get("adjustable", 0)),
            adjust_range_cm=d.get("adjust_range_cm") or None,
            requires_tools=d.get("requires_tools", ""),
            package_weight_kg=d.get("package_weight_kg"),
            extra_params=json.loads(d.get("extra_params", "{}")),
        )

    def _query(self, sql: str, params: tuple = ()) -> List[sqlite3.Row]:
        """Execute a database query and return a list of rows"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute(sql, params)
        rows = cur.fetchall()
        conn.close()
        return rows

    # ── Public search interface ──────────────────────────────────────────────────────

    def get_all_parts(self) -> List[IKEAPart]:
        """Get all parts in the database"""
        rows = self._query(
            "SELECT * FROM ikea_parts WHERE is_available = 1 ORDER BY part_category"
        )
        return [self._row_to_part(r) for r in rows]

    def get_by_category(self, category: str) -> List[IKEAPart]:
        """Search by parts category，categoryFor the Chinese classification name"""
        rows = self._query(
            "SELECT * FROM ikea_parts WHERE part_category = ? AND is_available = 1",
            (category,)
        )
        return [self._row_to_part(r) for r in rows]

    def get_panels(
        self,
        min_length_cm: Optional[float] = None,
        min_width_cm: Optional[float] = None,
        max_length_cm: Optional[float] = None,
        material_keyword: Optional[str] = None,
    ) -> List[IKEAPart]:
        """
        Retrieve desktop panel parts
        parameter:
            min_length_cm: minimum length（cm），If yes, require part length≥this value
            min_width_cm:  minimum width（cm）
            max_length_cm: maximum length（cm），slightly larger allowed
            material_keyword: Material keywords，like"solid wood particles"
        """
        conditions = ["part_category = 'sheet metal parts'", "is_available = 1"]
        params: List[Any] = []

        if min_length_cm is not None:
            # allow±15cmmatching range（IKEA desktop size fixed，Unable to customize）
            conditions.append("length_cm >= ?")
            params.append(min_length_cm - 15)
        if max_length_cm is not None:
            conditions.append("length_cm <= ?")
            params.append(max_length_cm + 15)
        if min_width_cm is not None:
            conditions.append("width_cm >= ?")
            params.append(min_width_cm - 10)
        if material_keyword:
            conditions.append("material LIKE ?")
            params.append(f"%{material_keyword}%")

        sql = f"SELECT * FROM ikea_parts WHERE {' AND '.join(conditions)} ORDER BY ABS(length_cm - {min_length_cm or 120})"
        rows = self._query(sql, tuple(params))
        return [self._row_to_part(r) for r in rows]

    def get_legs(
        self,
        target_height_cm: Optional[float] = None,
        adjustable: Optional[bool] = None,
        material_keyword: Optional[str] = None,
    ) -> List[IKEAPart]:
        """
        Retrieve table leg structural parts
        parameter:
            target_height_cm: Target table leg height（cm），If there is, it will be matched first.
            adjustable:       Is height adjustable required?
            material_keyword: Material keywords
        """
        conditions = ["part_category = 'Structural parts'", "is_available = 1"]
        params: List[Any] = []

        if adjustable is True:
            conditions.append("adjustable = 1")
        elif adjustable is False:
            conditions.append("adjustable = 0")
        if material_keyword:
            conditions.append("material LIKE ?")
            params.append(f"%{material_keyword}%")

        order = f"ABS(height_cm - {target_height_cm})" if target_height_cm else "height_cm"
        sql = f"SELECT * FROM ikea_parts WHERE {' AND '.join(conditions)} ORDER BY {order}"
        rows = self._query(sql, tuple(params))
        return [self._row_to_part(r) for r in rows]

    def get_functional_parts(self, keyword: str) -> List[IKEAPart]:
        """
        Search feature，Match name or description by keyword
        keyword: like"drawer"、"routing"
        """
        rows = self._query(
            """SELECT * FROM ikea_parts
               WHERE part_category = 'Functional parts' AND is_available = 1
               AND (part_name LIKE ? OR description LIKE ? OR part_name_en LIKE ?)""",
            (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%")
        )
        return [self._row_to_part(r) for r in rows]

    def get_connectors(self, thickness_mm: Optional[float] = None) -> List[IKEAPart]:
        """
        Retrieve connectors
        thickness_mm: Adapt to plate thickness（mm），If there is, it will be matched first.
        """
        conditions = ["part_category = 'Connector'", "is_available = 1"]
        params: List[Any] = []

        if thickness_mm is not None:
            # allow±3mmAdaptation range
            conditions.append("(compatible_thickness_mm IS NULL OR ABS(compatible_thickness_mm - ?) <= 3)")
            params.append(thickness_mm)

        sql = f"SELECT * FROM ikea_parts WHERE {' AND '.join(conditions)}"
        rows = self._query(sql, tuple(params))
        return [self._row_to_part(r) for r in rows]

    def get_auxiliary_parts(self) -> List[IKEAPart]:
        """Get all accessories（Floor mats, etc.）"""
        rows = self._query(
            "SELECT * FROM ikea_parts WHERE part_category = 'Auxiliary materials' AND is_available = 1"
        )
        return [self._row_to_part(r) for r in rows]

    def get_part_by_id(self, part_id: str) -> Optional[IKEAPart]:
        """Get precise information by part ID"""
        rows = self._query("SELECT * FROM ikea_parts WHERE part_id = ?", (part_id,))
        return self._row_to_part(rows[0]) if rows else None

    def get_parts_count(self) -> int:
        """Get the total number of parts in the database"""
        rows = self._query("SELECT COUNT(*) as cnt FROM ikea_parts WHERE is_available = 1")
        return rows[0]["cnt"] if rows else 0
