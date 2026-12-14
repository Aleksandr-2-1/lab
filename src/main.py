from src.services.auth_service import AuthService
from src.services.entity_services import EquipmentService

def login_or_register():
    auth = AuthService()
    while True:
        print("\\n=== Учёт оборудования ===")
        print("1. Войти")
        print("2. Зарегистрироваться")
        print("0. Завершить работу")
        choice = input("Выберите действие: ").strip()

        if choice == "0":
            return None
        if choice == "2":
            try:
                print("\\n=== Регистрация сотрудника ===")
                login = input("Новый логин: ").strip()
                password = input("Пароль (не менее 6 символов): ")
                full_name = input("ФИО: ").strip()
                auth.register(login, password, full_name)
                print("Регистрация прошла успешно. Теперь войдите в систему.")
            except (ValueError, RuntimeError) as error:
                print(f"Ошибка регистрации: {error}")
            continue
        if choice == "1":
            login = input("Логин: ").strip()
            password = input("Пароль: ")
            user = auth.authenticate(login, password)
            if user:
                print(f"Здравствуйте, {user['full_name']} ({user['role_name']})")
                return user
            print("Неверный логин или пароль")
        else:
            print("Неизвестная команда")

def equipment_menu(user):
    service = EquipmentService()
    while True:
        print("\\n=== Меню оборудования ===")
        print("1. Показать оборудование")
        can_manage = user["role_name"] in ("Администратор", "Специалист по учёту")
        if can_manage:
            print("2. Добавить оборудование")
        print("0. Выйти из аккаунта")
        choice = input("Выберите действие: ").strip()

        try:
            if choice == "1":
                rows = service.get_all_detailed()
                if not rows:
                    print("Оборудование не найдено")
                for item in rows:
                    print(
                        f"ID: {item['id']} | {item['inventory_number']} | {item['name']} | "
                        f"{item['status']} | Отдел: {item.get('department_name') or '—'} | "
                        f"Категория: {item.get('category_name') or '—'} | "
                        f"Сотрудник: {item.get('employee_name') or '—'}"
                    )
            elif choice == "2" and can_manage:
                inventory = input("Инвентарный номер: ").strip()
                name = input("Название: ").strip()
                manufacturer = input("Производитель (можно пусто): ").strip() or None
                model = input("Модель (можно пусто): ").strip() or None
                status = input("Статус [В наличии]: ").strip() or "В наличии"
                new_id = service.create_for_user(
                    user, inventory_number=inventory, name=name,
                    manufacturer=manufacturer, model=model, status=status
                )
                print(f"Оборудование добавлено. ID: {new_id}")
            elif choice == "0":
                break
            else:
                print("Неизвестная команда")
        except (ValueError, PermissionError) as error:
            print(f"Ошибка: {error}")
        except Exception as error:
            print(f"Операция не выполнена: {error}")

def main():
    while True:
        user = login_or_register()
        if user is None:
            print("Работа завершена")
            return
        equipment_menu(user)

if __name__ == "__main__":
    main()
