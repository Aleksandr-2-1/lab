from src.repositories.entities import (
    RoleRepository, UserRepository, DepartmentRepository, EmployeeRepository,
    CategoryRepository, EquipmentRepository, MovementRepository
)

class CrudService:
    """Сервисный CRUD: проверяет существование записи и передаёт работу репозиторию."""
    def __init__(self, repository):
        self.repository = repository

    def create(self, **data):
        return self.repository.create(**data)

    def get(self, item_id):
        item = self.repository.get_by_id(item_id)
        if item is None:
            raise ValueError("Запись не найдена")
        return item

    def get_all(self):
        return self.repository.get_all()

    def update(self, item_id, **data):
        self.get(item_id)
        return self.repository.update(item_id, **data)

    def delete(self, item_id):
        self.get(item_id)
        return self.repository.delete(item_id)

class RoleService(CrudService):
    def __init__(self): super().__init__(RoleRepository())

class UserService(CrudService):
    def __init__(self): super().__init__(UserRepository())

class DepartmentService(CrudService):
    def __init__(self): super().__init__(DepartmentRepository())

class EmployeeService(CrudService):
    def __init__(self): super().__init__(EmployeeRepository())

class CategoryService(CrudService):
    def __init__(self): super().__init__(CategoryRepository())

class EquipmentService(CrudService):
    def __init__(self): super().__init__(EquipmentRepository())

    @staticmethod
    def _check_manager(user):
        if user.get("role_name") not in ("Администратор", "Специалист по учёту"):
            raise PermissionError("Недостаточно прав для изменения оборудования")

    def get_all_detailed(self):
        return self.repository.get_detailed()

    def create_for_user(self, user, **data):
        self._check_manager(user)
        if not str(data.get("inventory_number", "")).strip():
            raise ValueError("Инвентарный номер обязателен")
        if not str(data.get("name", "")).strip():
            raise ValueError("Название оборудования обязательно")
        if data.get("cost") not in (None, ""):
            data["cost"] = float(data["cost"])
            if data["cost"] < 0:
                raise ValueError("Стоимость не может быть отрицательной")
        else:
            data["cost"] = None
        data["inventory_number"] = data["inventory_number"].strip()
        data["name"] = data["name"].strip()
        return self.create(**data)

    def update_for_user(self, user, item_id, **data):
        self._check_manager(user)
        return self.update(item_id, **data)

    def delete_for_user(self, user, item_id):
        self._check_manager(user)
        return self.delete(item_id)

class MovementService(CrudService):
    def __init__(self): super().__init__(MovementRepository())
