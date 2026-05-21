from datetime import date

from app.models import Department, Employee
from tests.factories import make_department, make_employee


class FakeDepartmentRepository:
    def __init__(self) -> None:
        self.departments: dict[int, Department] = {}
        self.next_id = 1
        self.deleted_department_ids: list[int] = []

    async def get_department_by_id(
        self,
        department_id: int,
    ) -> Department | None:
        return self.departments.get(department_id)

    async def get_department_by_name_and_parent_id(
        self,
        name: str,
        parent_id: int | None,
    ) -> Department | None:
        for department in self.departments.values():
            if department.name == name and department.parent_id == parent_id:
                return department

        return None

    async def get_children(
        self,
        department_id: int,
    ) -> list[Department]:
        return [
            department
            for department in self.departments.values()
            if department.parent_id == department_id
        ]

    async def create_department(
        self,
        name: str,
        parent_id: int | None = None,
    ) -> Department:
        department = make_department(
            department_id=self.next_id,
            name=name,
            parent_id=parent_id,
        )
        self.departments[department.id] = department
        self.next_id += 1

        return department

    async def update_department(
        self,
        department: Department,
        name: str,
        parent_id: int | None,
    ) -> Department:
        department.name = name
        department.parent_id = parent_id

        return department

    async def delete_department(
        self,
        department: Department,
    ) -> None:
        ids_to_delete = await self._collect_subtree_ids(department.id)

        for department_id in ids_to_delete:
            self.departments.pop(department_id, None)
            self.deleted_department_ids.append(department_id)

    async def _collect_subtree_ids(
        self,
        department_id: int,
    ) -> list[int]:
        ids = [department_id]
        children = await self.get_children(department_id)

        for child in children:
            child_ids = await self._collect_subtree_ids(child.id)
            ids.extend(child_ids)

        return ids


class FakeEmployeeRepository:
    def __init__(self) -> None:
        self.employees: dict[int, Employee] = {}
        self.next_id = 1
        self.reassigned_from_department_ids: list[int] = []
        self.reassigned_to_department_id: int | None = None

    async def create_employee(
        self,
        department_id: int,
        full_name: str,
        position: str,
        hired_at: date | None = None,
    ) -> Employee:
        employee = make_employee(
            employee_id=self.next_id,
            department_id=department_id,
            full_name=full_name,
            position=position,
            hired_at=hired_at,
        )
        self.employees[employee.id] = employee
        self.next_id += 1

        return employee

    async def get_employees_by_department_id(
        self,
        department_id: int,
    ) -> list[Employee]:
        return [
            employee
            for employee in self.employees.values()
            if employee.department_id == department_id
        ]

    async def reassign_employees(
        self,
        from_department_ids: list[int],
        to_department_id: int,
    ) -> None:
        self.reassigned_from_department_ids = from_department_ids
        self.reassigned_to_department_id = to_department_id

        for employee in self.employees.values():
            if employee.department_id in from_department_ids:
                employee.department_id = to_department_id