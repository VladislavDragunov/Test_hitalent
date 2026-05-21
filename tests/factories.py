from datetime import UTC, date, datetime

from app.models import Department, Employee


def make_department(
    department_id: int,
    name: str,
    parent_id: int | None = None,
) -> Department:
    department = Department(
        name=name,
        parent_id=parent_id,
    )
    department.id = department_id
    department.created_at = datetime.now(UTC)

    return department


def make_employee(
    employee_id: int,
    department_id: int,
    full_name: str = "Иванов Иван Иванович",
    position: str = "Developer",
    hired_at: date | None = None,
) -> Employee:
    employee = Employee(
        department_id=department_id,
        full_name=full_name,
        position=position,
        hired_at=hired_at,
    )
    employee.id = employee_id
    employee.created_at = datetime.now(UTC)

    return employee