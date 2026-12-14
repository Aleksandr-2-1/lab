from src.database import get_connection
from src.repositories.base import BaseRepository

class RoleRepository(BaseRepository):
    table, id_column = "roles", "role_id"
    allowed_columns = ("name",)

class UserRepository(BaseRepository):
    table, id_column = "users", "user_id"
    allowed_columns = ("login", "password_hash", "full_name", "role_id")

    def get_by_login(self, login):
        with get_connection() as db:
            row = db.execute("""
                SELECT u.*, r.name AS role_name
                FROM users AS u
                JOIN roles AS r ON r.role_id = u.role_id
                WHERE u.login = ?
            """, (login,)).fetchone()
            return dict(row) if row else None

class DepartmentRepository(BaseRepository):
    table, id_column = "departments", "id"
    allowed_columns = ("name",)

class EmployeeRepository(BaseRepository):
    table, id_column = "employees", "id"
    allowed_columns = ("full_name", "department_id")

class CategoryRepository(BaseRepository):
    table, id_column = "categories", "id"
    allowed_columns = ("name",)

class EquipmentRepository(BaseRepository):
    table, id_column = "equipment", "id"
    allowed_columns = (
        "inventory_number", "name", "serial_number", "manufacturer", "model",
        "acquisition_date", "cost", "status", "department_id", "category_id", "employee_id"
    )

    def get_detailed(self):
        with get_connection() as db:
            rows = db.execute("""
                SELECT e.*, d.name AS department_name,
                       c.name AS category_name, p.full_name AS employee_name
                FROM equipment AS e
                LEFT JOIN departments AS d ON d.id = e.department_id
                LEFT JOIN categories AS c ON c.id = e.category_id
                LEFT JOIN employees AS p ON p.id = e.employee_id
                ORDER BY e.id
            """).fetchall()
            return [dict(row) for row in rows]

class MovementRepository(BaseRepository):
    table, id_column = "movements", "id"
    allowed_columns = (
        "equipment_id", "employee_id", "user_id", "previous_location",
        "new_location", "movement_date", "return_date", "reason"
    )
