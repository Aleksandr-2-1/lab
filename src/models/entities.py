from dataclasses import dataclass
from typing import Optional

@dataclass
class Role:
    role_id: Optional[int]
    name: str

@dataclass
class User:
    user_id: Optional[int]
    login: str
    password_hash: str
    full_name: str
    role_id: int
    role_name: Optional[str] = None

@dataclass
class Department:
    id: Optional[int]
    name: str

@dataclass
class Employee:
    id: Optional[int]
    full_name: str
    department_id: int

@dataclass
class Category:
    id: Optional[int]
    name: str

@dataclass
class Equipment:
    id: Optional[int]
    inventory_number: str
    name: str
    serial_number: Optional[str] = None
    manufacturer: Optional[str] = None
    model: Optional[str] = None
    acquisition_date: Optional[str] = None
    cost: Optional[float] = None
    status: str = "В наличии"
    department_id: Optional[int] = None
    category_id: Optional[int] = None
    employee_id: Optional[int] = None

@dataclass
class Movement:
    id: Optional[int]
    equipment_id: int
    employee_id: int
    user_id: int
    previous_location: Optional[str]
    new_location: Optional[str]
    movement_date: str
    return_date: Optional[str] = None
    reason: Optional[str] = None
