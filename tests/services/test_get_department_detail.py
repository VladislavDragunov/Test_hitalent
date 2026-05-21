import pytest

from app.services.departments import DepartmentService
from tests.factories import make_department, make_employee
from tests.fakes import FakeDepartmentRepository, FakeEmployeeRepository


@pytest.mark.asyncio
async def test_get_department_detail_with_children_and_employees(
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

    employee_repository.employees[1] = make_employee(
        employee_id=1,
        department_id=1,
    )

    result = await department_service.get_department_detail(
        department_id=1,
        depth=1,
        include_employees=True,
    )

    assert result.department.id == 1
    assert result.department.name == "IT"
    assert len(result.employees) == 1
    assert result.employees[0].department_id == 1
    assert len(result.children) == 1
    assert result.children[0].department.id == 2
    assert result.children[0].department.name == "Backend"