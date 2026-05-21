from datetime import date

import pytest
from fastapi import HTTPException

from app.schemas.employees import EmployeeCreate
from app.services.departments import DepartmentService
from tests.factories import make_department
from tests.fakes import FakeDepartmentRepository, FakeEmployeeRepository


@pytest.mark.asyncio
async def test_create_employee_success(
    department_service: DepartmentService,
    department_repository: FakeDepartmentRepository,
    employee_repository: FakeEmployeeRepository,
) -> None:
    department_repository.departments[1] = make_department(
        department_id=1,
        name="IT",
    )

    employee_data = EmployeeCreate(
        full_name="Иванов Иван Иванович",
        position="Developer",
        hired_at=date(2024, 1, 15),
    )

    employee = await department_service.create_employee(
        department_id=1,
        employee_data=employee_data,
    )

    assert employee.id == 1
    assert employee.department_id == 1
    assert employee.full_name == "Иванов Иван Иванович"
    assert employee_repository.employees[1] == employee


@pytest.mark.asyncio
async def test_create_employee_department_not_found(
    department_service: DepartmentService,
) -> None:
    employee_data = EmployeeCreate(
        full_name="Иванов Иван Иванович",
        position="Developer",
        hired_at=None,
    )

    with pytest.raises(HTTPException) as exc_info:
        await department_service.create_employee(
            department_id=999,
            employee_data=employee_data,
        )

    assert exc_info.value.status_code == 404