import hashlib
import hmac
import os
from src.repositories.entities import UserRepository, RoleRepository

# Совместимость с тестовыми хешами из предыдущей версии проекта.
LEGACY_PASSWORDS = {
    "test_hash_1": "Admin123",
    "test_hash_2": "Employee123",
    "test_hash_3": "Specialist123",
}

def hash_password(password):
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 200_000)
    return f"pbkdf2_sha256${salt.hex()}${digest.hex()}"

def verify_password(password, stored_hash):
    if stored_hash in LEGACY_PASSWORDS:
        return hmac.compare_digest(password, LEGACY_PASSWORDS[stored_hash])
    try:
        algorithm, salt_hex, digest_hex = stored_hash.split("$", 2)
        if algorithm != "pbkdf2_sha256":
            return False
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), 200_000
        )
        return hmac.compare_digest(digest.hex(), digest_hex)
    except (ValueError, TypeError):
        return False

class AuthService:
    def __init__(self):
        self.users = UserRepository()
        self.roles = RoleRepository()

    def authenticate(self, login, password):
        user = self.users.get_by_login(login.strip())
        if not user or not verify_password(password, user["password_hash"]):
            return None
        if user["password_hash"] in LEGACY_PASSWORDS:
            self.users.update(
                user["user_id"], password_hash=hash_password(password)
            )
        return user

    def register(self, login, password, full_name):
        login = login.strip()
        full_name = full_name.strip()
        if len(login) < 3:
            raise ValueError("Логин должен содержать не менее 3 символов")
        if len(password) < 6:
            raise ValueError("Пароль должен содержать не менее 6 символов")
        if not full_name:
            raise ValueError("Укажите ФИО")
        if self.users.get_by_login(login):
            raise ValueError("Такой логин уже зарегистрирован")
        # Открытая регистрация создаёт только обычного сотрудника.
        employee_role = next(
            (r for r in self.roles.get_all() if r["name"] == "Сотрудник"), None
        )
        if not employee_role:
            raise ValueError("В базе не найдена роль «Сотрудник»")
        return self.users.create(
            login=login,
            password_hash=hash_password(password),
            full_name=full_name,
            role_id=employee_role["role_id"]
        )
