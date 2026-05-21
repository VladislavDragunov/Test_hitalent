from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.repositories.departments import DepartmentRepository
from app.repositories.employees import EmployeeRepository
from app.services.departments import DepartmentService


SessionDep = Annotated[AsyncSession, Depends(get_session)]


def get_department_repository(
    session: SessionDep,
) -> DepartmentRepository:
    return DepartmentRepository(session)


DepartmentRepositoryDep = Annotated[
    DepartmentRepository,
    Depends(get_department_repository),
]


def get_employee_repository(
    session: SessionDep,
) -> EmployeeRepository:
    return EmployeeRepository(session)


EmployeeRepositoryDep = Annotated[
    EmployeeRepository,
    Depends(get_employee_repository),
]


def get_department_service(
    department_repository: DepartmentRepositoryDep,
    employee_repository: EmployeeRepositoryDep,
) -> DepartmentService:
    return DepartmentService(
        department_repository=department_repository,
        employee_repository=employee_repository,
    )


DepartmentServiceDep = Annotated[
    DepartmentService,
    Depends(get_department_service),
]