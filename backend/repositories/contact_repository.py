from typing import Any

from database.db import get_connection

SORT_CLAUSES = {
    "name": "name COLLATE NOCASE ASC, id DESC",
    "newest": "created_at DESC, id DESC",
    "oldest": "created_at ASC, id ASC",
}


class ContactRepository:
    """Parameterized SQLite data-access layer for contacts."""

    def __init__(self, db_path: str | None = None):
        self.db_path = db_path

    @staticmethod
    def _row_to_dict(row: Any) -> dict[str, Any]:
        return {
            "id": row["id"],
            "name": row["name"],
            "phone": row["phone"],
            "email": row["email"] or "",
            "notes": row["notes"] or "",
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }

    def list_contacts(
        self, query: str | None = None, sort: str = "name"
    ) -> list[dict[str, Any]]:
        order_by = SORT_CLAUSES.get(sort, SORT_CLAUSES["name"])

        with get_connection(self.db_path) as conn:
            if query and query.strip():
                pattern = f"%{query.strip()}%"
                digits = "".join(ch for ch in query if ch.isdigit())
                if digits:
                    digit_pattern = f"%{digits}%"
                    sql = (
                        f"SELECT * FROM contacts "
                        f"WHERE name LIKE ? ESCAPE '\\' "
                        f"OR phone LIKE ? ESCAPE '\\' "
                        f"OR normalized_phone LIKE ? ESCAPE '\\' "
                        f"OR email LIKE ? ESCAPE '\\' "
                        f"OR notes LIKE ? ESCAPE '\\' "
                        f"ORDER BY {order_by}"
                    )
                    escaped = self._escape_like(query.strip())
                    like = f"%{escaped}%"
                    rows = conn.execute(
                        sql, (like, like, digit_pattern, like, like)
                    ).fetchall()
                else:
                    escaped = self._escape_like(query.strip())
                    like = f"%{escaped}%"
                    sql = (
                        f"SELECT * FROM contacts "
                        f"WHERE name LIKE ? ESCAPE '\\' "
                        f"OR phone LIKE ? ESCAPE '\\' "
                        f"OR email LIKE ? ESCAPE '\\' "
                        f"OR notes LIKE ? ESCAPE '\\' "
                        f"ORDER BY {order_by}"
                    )
                    rows = conn.execute(sql, (like, like, like, like)).fetchall()
            else:
                rows = conn.execute(
                    f"SELECT * FROM contacts ORDER BY {order_by}"
                ).fetchall()

        return [self._row_to_dict(row) for row in rows]

    @staticmethod
    def _escape_like(value: str) -> str:
        return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")

    def get_by_id(self, contact_id: int) -> dict[str, Any] | None:
        with get_connection(self.db_path) as conn:
            row = conn.execute(
                "SELECT * FROM contacts WHERE id = ?", (contact_id,)
            ).fetchone()
        return self._row_to_dict(row) if row else None

    def get_by_normalized_phone(
        self, normalized_phone: str, exclude_id: int | None = None
    ) -> dict[str, Any] | None:
        with get_connection(self.db_path) as conn:
            if exclude_id is not None:
                row = conn.execute(
                    "SELECT * FROM contacts WHERE normalized_phone = ? AND id != ?",
                    (normalized_phone, exclude_id),
                ).fetchone()
            else:
                row = conn.execute(
                    "SELECT * FROM contacts WHERE normalized_phone = ?",
                    (normalized_phone,),
                ).fetchone()
        return self._row_to_dict(row) if row else None

    def create(
        self,
        name: str,
        phone: str,
        normalized_phone: str,
        email: str = "",
        notes: str = "",
    ) -> dict[str, Any]:
        with get_connection(self.db_path) as conn:
            cursor = conn.execute(
                """
                INSERT INTO contacts (name, phone, normalized_phone, email, notes)
                VALUES (?, ?, ?, ?, ?)
                """,
                (name, phone, normalized_phone, email, notes),
            )
            row = conn.execute(
                "SELECT * FROM contacts WHERE id = ?", (cursor.lastrowid,)
            ).fetchone()
        return self._row_to_dict(row)

    def update(
        self,
        contact_id: int,
        name: str,
        phone: str,
        normalized_phone: str,
        email: str = "",
        notes: str = "",
    ) -> dict[str, Any] | None:
        with get_connection(self.db_path) as conn:
            cursor = conn.execute(
                """
                UPDATE contacts
                SET name = ?,
                    phone = ?,
                    normalized_phone = ?,
                    email = ?,
                    notes = ?,
                    updated_at = strftime('%Y-%m-%dT%H:%M:%SZ', 'now')
                WHERE id = ?
                """,
                (name, phone, normalized_phone, email, notes, contact_id),
            )
            if cursor.rowcount == 0:
                return None
            row = conn.execute(
                "SELECT * FROM contacts WHERE id = ?", (contact_id,)
            ).fetchone()
        return self._row_to_dict(row)

    def delete(self, contact_id: int) -> bool:
        with get_connection(self.db_path) as conn:
            cursor = conn.execute(
                "DELETE FROM contacts WHERE id = ?", (contact_id,)
            )
            return cursor.rowcount > 0
