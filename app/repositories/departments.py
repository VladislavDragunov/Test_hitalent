from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Department


class DepartmentRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_department_by_id(self, department_id: int) -> Department | None:
        result = await self._session.get(Department, department_id)
        return result

    async def get_department_by_name_and_parent_id(
        self,
        name: str,
        parent_id: int | None,
    ) -> Department | None:
        stmt = select(Department).where(
            Department.name == name,
            Department.parent_id == parent_id,
        )

        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def create_department(
        self,
        name: str,
        parent_id: int | None = None,
    ) -> Department:
        department = Department(
            name=name,
            parent_id=parent_id,
        )

        self._session.add(department)

        try:
            await self._session.commit()
        except IntegrityError:
            await self._session.rollback()
            raise

        await self._session.refresh(department)
        return department

    async def get_children(self, department_id: int) -> list[Department]:
        stmt = select(Department).where(
            Department.parent_id == department_id,
        )

        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def update_department(
        self,
        department: Department,
        name: str,
        parent_id: int | None,
    ) -> Department:
        department.name = name
        department.parent_id = parent_id

        try:
            await self._session.commit()
        except IntegrityError:
            await self._session.rollback()
            raise

        await self._session.refresh(department)
        return department

    async def delete_department(
        self,
        department: Department,
    ) -> None:
        await self._session.delete(department)

        try:
            await self._session.commit()
        except IntegrityError:
            await self._session.rollback()
            raise
