import pytest
from fastapi import HTTPException

from app.schemas.departments import DepartmentCreate
from app.services.departments import DepartmentService
from tests.factories import make_department
from tests.fakes import FakeDepartmentRepository


@pytest.mark.asyncio
async def test_create_root_department_success(
    department_service: DepartmentService,
    department_repository: FakeDepartmentRepository,
) -> None:
    department_data = DepartmentCreate(
        name="IT",
        parent_id=None,
    )

    department = await department_service.create_department(department_data)

    assert department.id == 1
    assert department.name == "IT"
    assert department.parent_id is None
    assert department_repository.departments[1] == department


@pytest.mark.asyncio
async def test_create_department_parent_not_found(
    department_service: DepartmentService,
) -> None:
    department_data = DepartmentCreate(
        name="Backend",
        parent_id=999,
    )

    with pytest.raises(HTTPException) as exc_info:
        await department_service.create_department(department_data)

    assert exc_info.value.status_code == 404
    assert exc_info.value.detail == "Родительское подразделение не найдено."


@pytest.mark.asyncio
async def test_create_department_duplicate_name_in_same_parent(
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
    department_repository.next_id = 3

    department_data = DepartmentCreate(
        name="Backend",
        parent_id=1,
    )

    with pytest.raises(HTTPException) as exc_info:
        await department_service.create_department(department_data)

    assert exc_info.value.status_code == 409