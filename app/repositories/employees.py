from datetime import date

from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Employee


class EmployeeRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create_employee(
        self,
        department_id: int,
        full_name: str,
        position: str,
        hired_at: date | None = None,
    ) -> Employee:
        employee = Employee(
            department_id=department_id,
            full_name=full_name,
            position=position,
            hired_at=hired_at,
        )

        self._session.add(employee)

        try:
            await self._session.commit()
        except IntegrityError:
            await self._session.rollback()
            raise

        await self._session.refresh(employee)
        return employee

    async def get_employees_by_department_id(
        self,
        department_id: int,
    ) -> list[Employee]:
        stmt = (
            select(Employee)
            .where(Employee.department_id == department_id)
            .order_by(Employee.full_name)
        )

        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def reassign_employees(
        self,
        from_department_ids: list[int],
        to_department_id: int,
    ) -> None:
        stmt = (
            update(Employee)
            .where(Employee.department_id.in_(from_department_ids))
            .values(department_id=to_department_id)
        )

        try:
            await self._session.execute(stmt)
            await self._session.commit()
        except IntegrityError:
            await self._session.rollback()
            raise
