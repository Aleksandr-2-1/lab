"""Универсальный экспорт связанных данных SQLite в JSON, CSV, XML и YAML."""

from __future__ import annotations

import csv
import json
import sqlite3
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError as exc:  # pragma: no cover - depends on environment
    raise ImportError(
        "Для экспорта в YAML установите PyYAML: python -m pip install PyYAML"
    ) from exc


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = PROJECT_ROOT / "database" / "equipment.db"
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "out"

# Настройки выбранной таблицы и её связей.
# Для другой таблицы достаточно заменить SQL-запрос и эту структуру.
SQL_QUERY = """
SELECT
    m.id AS movement_id,
    m.previous_location,
    m.new_location,
    m.movement_date,
    m.return_date,
    m.reason,
    e.id AS equipment_id,
    e.inventory_number,
    e.name AS equipment_name,
    e.serial_number,
    e.manufacturer,
    e.model,
    e.status AS equipment_status,
    e.cost,
    c.id AS category_id,
    c.name AS category_name,
    emp.id AS employee_id,
    emp.full_name AS employee_name,
    d.id AS department_id,
    d.name AS department_name,
    u.user_id AS registered_by_id,
    u.login AS registered_by_login,
    u.full_name AS registered_by_name,
    r.name AS registered_by_role
FROM movements AS m
JOIN equipment AS e ON e.id = m.equipment_id
JOIN employees AS emp ON emp.id = m.employee_id
LEFT JOIN categories AS c ON c.id = e.category_id
LEFT JOIN departments AS d ON d.id = e.department_id
JOIN users AS u ON u.user_id = m.user_id
JOIN roles AS r ON r.role_id = u.role_id
ORDER BY m.movement_date, m.id
"""

# Значения-строки — названия столбцов из SQL-запроса.
# Вложенные словари задают структуру связанных данных.
RECORD_STRUCTURE: dict[str, Any] = {
    "movement": {
        "id": "movement_id",
        "previous_location": "previous_location",
        "new_location": "new_location",
        "movement_date": "movement_date",
        "return_date": "return_date",
        "reason": "reason",
    },
    "equipment": {
        "id": "equipment_id",
        "inventory_number": "inventory_number",
        "name": "equipment_name",
        "serial_number": "serial_number",
        "manufacturer": "manufacturer",
        "model": "model",
        "status": "equipment_status",
        "cost": "cost",
        "category": {"id": "category_id", "name": "category_name"},
        "department": {"id": "department_id", "name": "department_name"},
    },
    "employee": {"id": "employee_id", "full_name": "employee_name"},
    "registered_by": {
        "id": "registered_by_id",
        "login": "registered_by_login",
        "full_name": "registered_by_name",
        "role": "registered_by_role",
    },
}


def fetch_rows(
    db_path: str | Path = DEFAULT_DB_PATH,
    query: str = SQL_QUERY,
) -> list[dict[str, Any]]:
    """Выполняет SQL-запрос и возвращает строки в виде словарей."""
    db_path = Path(db_path)
    if not db_path.is_file():
        raise FileNotFoundError(f"Файл базы данных не найден: {db_path}")

    with sqlite3.connect(db_path) as connection:
        connection.row_factory = sqlite3.Row
        return [dict(row) for row in connection.execute(query).fetchall()]


def build_records(
    rows: list[dict[str, Any]],
    structure: dict[str, Any] = RECORD_STRUCTURE,
) -> list[dict[str, Any]]:
    """Собирает вложенные записи по заданной структуре, не зависящей от таблиц."""
    def build_part(row: dict[str, Any], template: Any) -> Any:
        if isinstance(template, dict):
            return {key: build_part(row, value) for key, value in template.items()}
        return row.get(template)

    return [build_part(row, structure) for row in rows]


def _to_xml(parent: ET.Element, value: Any) -> None:
    """Рекурсивно преобразует словари и списки в XML-элементы."""
    if isinstance(value, dict):
        for key, child_value in value.items():
            child = ET.SubElement(parent, str(key))
            _to_xml(child, child_value)
    elif isinstance(value, list):
        for item in value:
            child = ET.SubElement(parent, "item")
            _to_xml(child, item)
    elif value is not None:
        parent.text = str(value)


def _flatten_record(record: dict[str, Any]) -> dict[str, Any]:
    """Преобразует вложенную запись в плоскую строку CSV."""
    flat: dict[str, Any] = {}

    def visit(value: Any, prefix: str = "") -> None:
        if isinstance(value, dict):
            for key, child in value.items():
                visit(child, f"{prefix}_{key}" if prefix else key)
        else:
            flat[prefix] = "" if value is None else value

    visit(record)
    return flat


def _structure_columns(structure: dict[str, Any], prefix: str = "") -> list[str]:
    """Получает заголовки CSV даже тогда, когда SQL-запрос вернул 0 строк."""
    columns: list[str] = []
    for key, value in structure.items():
        name = f"{prefix}_{key}" if prefix else key
        if isinstance(value, dict):
            columns.extend(_structure_columns(value, name))
        else:
            columns.append(name)
    return columns


def export_data(
    db_path: str | Path = DEFAULT_DB_PATH,
    output_dir: str | Path = DEFAULT_OUTPUT_DIR,
    query: str = SQL_QUERY,
    structure: dict[str, Any] = RECORD_STRUCTURE,
    xml_root_name: str = "records",
) -> dict[str, Path]:
    """Экспортирует записи в четыре формата по переданным настройкам."""
    rows = fetch_rows(db_path, query)
    records = build_records(rows, structure)

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    json_path = output_dir / "data.json"
    csv_path = output_dir / "data.csv"
    xml_path = output_dir / "data.xml"
    yaml_path = output_dir / "data.yaml"

    json_path.write_text(
        json.dumps(records, ensure_ascii=False, indent=4), encoding="utf-8"
    )

    root = ET.Element(xml_root_name)
    for record in records:
        record_element = ET.SubElement(root, "record")
        _to_xml(record_element, record)
    ET.indent(root, space="    ")
    ET.ElementTree(root).write(xml_path, encoding="utf-8", xml_declaration=True)

    yaml_path.write_text(
        yaml.safe_dump(records, allow_unicode=True, sort_keys=False), encoding="utf-8"
    )

    flat_records = [_flatten_record(record) for record in records]
    fieldnames = _structure_columns(structure)
    with csv_path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(flat_records)

    return {
        "json": json_path,
        "csv": csv_path,
        "xml": xml_path,
        "yaml": yaml_path,
    }


def main() -> None:
    paths = export_data()
    print("Экспорт завершён:")
    for format_name, path in paths.items():
        print(f"{format_name.upper()}: {path}")


if __name__ == "__main__":
    main()
