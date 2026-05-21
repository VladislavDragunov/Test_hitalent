import pytest
from fastapi import HTTPException

from app.schemas.departments import DeleteDepartmentMode
from app.services.departments import DepartmentService
from tests.factories import make_department, make_employee
from tests.fakes import FakeDepartmentRepository, FakeEmployeeRepository


@pytest.mark.asyncio
async def test_delete_department_cascade_success(
    department_service: DepartmentService,
    department_repository: FakeDepartmentRepository,
) -> None:
    department_repository.departments[1] = make_department(
        department_id=1,
        name="IT",
    )
    department_repository.departments[2] = make_department(
        department_id=2,
        name="Backend",
        parent_id=1,
    )

    await department_service.delete_department(
        department_id=1,
        mode=DeleteDepartmentMode.cascade,
        reassign_to_department_id=None,
    )

    assert 1 not in department_repository.departments
    assert 2 not in department_repository.departments


@pytest.mark.asyncio
async def test_delete_department_reassign_requires_target_department(
    department_service: DepartmentService,
    department_repository: FakeDepartmentRepository,
) -> None:
    department_repository.departments[1] = make_department(
        department_id=1,
        name="IT",
    )

    with pytest.raises(HTTPException) as exc_info:
        await department_service.delete_department(
            department_id=1,
            mode=DeleteDepartmentMode.reassign,
            reassign_to_department_id=None,
        )

    assert exc_info.value.status_code == 400


@pytest.mark.asyncio
async def test_delete_department_reassign_success(
    department_service: DepartmentService,
    department_repository: FakeDepartmentRepository,
    employee_repository: FakeEmployeeRepository,
) -> None:
    department_repository.departments[1] = make_department(
        department_id=1,
        name="IT",
    )
    department_repository.departments[2] = make_department(
        department_id=2,
        name="Backend",
        parent_id=1,
    )
    department_repository.departments[3] = make_department(
        department_id=3,
        name="HR",
    )

    employee_repository.employees[1] = make_employee(
        employee_id=1,
        department_id=1,
    )
    employee_repository.employees[2] = make_employee(
        employee_id=2,
        department_id=2,
    )

    await department_service.delete_department(
        department_id=1,
        mode=DeleteDepartmentMode.reassign,
        reassign_to_department_id=3,
    )

    assert 1 not in department_repository.departments
    assert 2 not in department_repository.departments
    assert 3 in department_repository.departments

    assert employee_repository.employees[1].department_id == 3
    assert employee_repository.employees[2].department_id == 3
    assert employee_repository.reassigned_from_department_ids == [1, 2]
    assert employee_repository.reassigned_to_department_id == 3