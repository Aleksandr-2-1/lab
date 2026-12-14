from src.database import get_connection

class BaseRepository:
    """Общие CRUD-операции. Имена таблиц и колонок задаются только в классах-наследниках."""
    table = None
    id_column = "id"
    allowed_columns = ()

    def _validate_data(self, data):
        unknown = set(data) - set(self.allowed_columns)
        if unknown:
            raise ValueError(f"Недопустимые поля: {', '.join(sorted(unknown))}")
        if not data:
            raise ValueError("Не переданы данные для сохранения")

    def create(self, **data):
        self._validate_data(data)
        columns = ", ".join(data)
        placeholders = ", ".join("?" for _ in data)
        with get_connection() as db:
            cursor = db.execute(
                f"INSERT INTO {self.table} ({columns}) VALUES ({placeholders})",
                tuple(data.values())
            )
            return cursor.lastrowid

    def get_by_id(self, item_id):
        with get_connection() as db:
            row = db.execute(
                f"SELECT * FROM {self.table} WHERE {self.id_column} = ?",
                (item_id,)
            ).fetchone()
            return dict(row) if row else None

    def get_all(self):
        with get_connection() as db:
            rows = db.execute(f"SELECT * FROM {self.table} ORDER BY {self.id_column}").fetchall()
            return [dict(row) for row in rows]

    def update(self, item_id, **data):
        self._validate_data(data)
        assignments = ", ".join(f"{column} = ?" for column in data)
        with get_connection() as db:
            cursor = db.execute(
                f"UPDATE {self.table} SET {assignments} WHERE {self.id_column} = ?",
                (*data.values(), item_id)
            )
            return cursor.rowcount > 0

    def delete(self, item_id):
        with get_connection() as db:
            cursor = db.execute(
                f"DELETE FROM {self.table} WHERE {self.id_column} = ?",
                (item_id,)
            )
            return cursor.rowcount > 0
