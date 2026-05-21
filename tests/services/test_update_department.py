import pytest
from fastapi import HTTPException

from app.schemas.departments import DepartmentUpdate
from app.services.departments import DepartmentService
from tests.factories import make_department
from tests.fakes import FakeDepartmentRepository


@pytest.mark.asyncio
async def test_update_department_success(
    department_service: DepartmentService,
    department_repository: FakeDepartmentRepository,
) -> None:
    department_repository.departments[1] = make_department(
        department_id=1,
        name="IT",
    )

    department_data = DepartmentUpdate(
        name="Engineering",
    )

    department = await department_service.update_department(
        department_id=1,
        department_data=department_data,
    )

    assert department.id == 1
    assert department.name == "Engineering"


@pytest.mark.asyncio
async def test_update_department_parent_itself_error(
    department_service: DepartmentService,
    department_repository: FakeDepartmentRepository,
) -> None:
    department_repository.departments[1] = make_department(
        department_id=1,
        name="IT",
    )

    department_data = DepartmentUpdate(
        parent_id=1,
    )

    with pytest.raises(HTTPException) as exc_info:
        await department_service.update_department(
            department_id=1,
            department_data=department_data,
        )

    assert exc_info.value.status_code == 409


@pytest.mark.asyncio
async def test_update_department_cycle_error(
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

    department_data = DepartmentUpdate(
        parent_id=2,
    )

    with pytest.raises(HTTPException) as exc_info:
        await department_service.update_department(
            department_id=1,
            department_data=department_data,
        )

    assert exc_info.value.status_code == 409