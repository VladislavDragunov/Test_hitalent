from collections.abc import Generator
from typing import cast

import pytest

from app.repositories.departments import DepartmentRepository
from app.repositories.employees import EmployeeRepository
from app.services.departments import DepartmentService
from tests.fakes import FakeDepartmentRepository, FakeEmployeeRepository


@pytest.fixture
def department_repository() -> FakeDepartmentRepository:
    return FakeDepartmentRepository()


@pytest.fixture
def employee_repository() -> FakeEmployeeRepository:
    return FakeEmployeeRepository()


@pytest.fixture
def department_service(
    department_repository: FakeDepartmentRepository,
    employee_repository: FakeEmployeeRepository,
) -> DepartmentService:
    return DepartmentService(
        department_repository=cast(DepartmentRepository, department_repository),
        employee_repository=cast(EmployeeRepository, employee_repository),
    )