import unittest
from dataclasses import is_dataclass
from src.models.entities import (
    Role, User, Department, Employee, Category, Equipment, Movement
)

class ModelTests(unittest.TestCase):
    def test_all_table_models_are_dataclasses(self):
        for model in (Role, User, Department, Employee, Category, Equipment, Movement):
            with self.subTest(model=model.__name__):
                self.assertTrue(is_dataclass(model))

if __name__ == "__main__":
    unittest.main()
