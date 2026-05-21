import logging

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError

from app.models import Department, Employee
from app.repositories.departments import DepartmentRepository
from app.repositories.employees import EmployeeRepository
from app.schemas.departments import (
    DepartmentCreate,
    DepartmentDetailRead,
    DepartmentRead,
    DepartmentUpdate,
    DeleteDepartmentMode,
)
from app.schemas.employees import EmployeeCreate, EmployeeRead


logger = logging.getLogger(__name__)


class DepartmentService:
    def __init__(
        self,
        department_repository: DepartmentRepository,
        employee_repository: EmployeeRepository,
    ) -> None:
        self._department_repository = department_repository
        self._employee_repository = employee_repository

    async def create_department(
        self,
        department_data: DepartmentCreate,
    ) -> Department:
        logger.info(
            "Creating department: name=%s, parent_id=%s",
            department_data.name,
            department_data.parent_id,
        )

        if department_data.parent_id is not None:
            parent = await self._department_repository.get_department_by_id(
                department_data.parent_id,
            )

            if parent is None:
                logger.warning(
                    "Parent department not found: parent_id=%s",
                    department_data.parent_id,
                )
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Родительское подразделение не найдено.",
                )

        existing_department = (
            await self._department_repository.get_department_by_name_and_parent_id(
                name=department_data.name,
                parent_id=department_data.parent_id,
            )
        )

        if existing_department is not None:
            logger.warning(
                "Department already exists: name=%s, parent_id=%s",
                department_data.name,
                department_data.parent_id,
            )
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=(
                    "Подразделение с таким названием уже существует "
                    "в выбранном родительском подразделении."
                ),
            )

        try:
            department = await self._department_repository.create_department(
                name=department_data.name,
                parent_id=department_data.parent_id,
            )
        except IntegrityError as exc:
            logger.exception(
                "Failed to create department: name=%s, parent_id=%s",
                department_data.name,
                department_data.parent_id,
            )
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Не удалось создать подразделение.",
            ) from exc

        logger.info(
            "Department created: id=%s, name=%s, parent_id=%s",
            department.id,
            department.name,
            department.parent_id,
        )

        return department

    async def create_employee(
        self,
        department_id: int,
        employee_data: EmployeeCreate,
    ) -> Employee:
        logger.info(
            "Creating employee: department_id=%s, full_name=%s",
            department_id,
            employee_data.full_name,
        )

        department = await self._department_repository.get_department_by_id(
            department_id,
        )

        if department is None:
            logger.warning(
                "Department not found for employee creation: department_id=%s",
                department_id,
            )
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Подразделение для создания сотрудника не найдено.",
            )

        try:
            employee = await self._employee_repository.create_employee(
                department_id=department_id,
                full_name=employee_data.full_name,
                position=employee_data.position,
                hired_at=employee_data.hired_at,
            )
        except IntegrityError as exc:
            logger.exception(
                "Failed to create employee: department_id=%s, full_name=%s",
                department_id,
                employee_data.full_name,
            )
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Не удалось создать сотрудника.",
            ) from exc

        logger.info(
            "Employee created: id=%s, department_id=%s",
            employee.id,
            employee.department_id,
        )

        return employee

    async def get_department_detail(
        self,
        department_id: int,
        depth: int,
        include_employees: bool,
    ) -> DepartmentDetailRead:
        logger.info(
            "Getting department detail: department_id=%s, depth=%s, "
            "include_employees=%s",
            department_id,
            depth,
            include_employees,
        )

        department = await self._department_repository.get_department_by_id(
            department_id,
        )

        if department is None:
            logger.warning(
                "Department not found: department_id=%s",
                department_id,
            )
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Подразделение не найдено.",
            )

        return await self._build_department_tree(
            department=department,
            depth=depth,
            include_employees=include_employees,
        )

    async def update_department(
        self,
        department_id: int,
        department_data: DepartmentUpdate,
    ) -> Department:
        logger.info(
            "Updating department: department_id=%s",
            department_id,
        )

        department = await self._department_repository.get_department_by_id(
            department_id,
        )

        if department is None:
            logger.warning(
                "Department not found for update: department_id=%s",
                department_id,
            )
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Подразделение не найдено.",
            )

        new_name = department.name
        new_parent_id = department.parent_id

        if "name" in department_data.model_fields_set:
            if department_data.name is not None:
                new_name = department_data.name

        if "parent_id" in department_data.model_fields_set:
            new_parent_id = department_data.parent_id

            if new_parent_id == department.id:
                logger.warning(
                    "Department cannot be parent of itself: department_id=%s",
                    department_id,
                )
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Подразделение не может быть родителем самого себя.",
                )

            if new_parent_id is not None:
                parent = await self._department_repository.get_department_by_id(
                    new_parent_id,
                )

                if parent is None:
                    logger.warning(
                        "New parent department not found: parent_id=%s",
                        new_parent_id,
                    )
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail="Новое родительское подразделение не найдено.",
                    )

                is_cycle = await self._is_department_in_subtree(
                    department_id=department.id,
                    possible_child_id=new_parent_id,
                )

                if is_cycle:
                    logger.warning(
                        "Cycle detected while updating department: "
                        "department_id=%s, new_parent_id=%s",
                        department.id,
                        new_parent_id,
                    )
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail=(
                            "Нельзя переместить подразделение внутрь "
                            "его собственного поддерева."
                        ),
                    )

        existing_department = (
            await self._department_repository.get_department_by_name_and_parent_id(
                name=new_name,
                parent_id=new_parent_id,
            )
        )

        if existing_department is not None and existing_department.id != department.id:
            logger.warning(
                "Department with same name already exists: name=%s, parent_id=%s",
                new_name,
                new_parent_id,
            )
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=(
                    "Подразделение с таким названием уже существует "
                    "в выбранном родительском подразделении."
                ),
            )

        try:
            updated_department = await self._department_repository.update_department(
                department=department,
                name=new_name,
                parent_id=new_parent_id,
            )
        except IntegrityError as exc:
            logger.exception(
                "Failed to update department: department_id=%s",
                department_id,
            )
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Не удалось обновить подразделение.",
            ) from exc

        logger.info(
            "Department updated: id=%s, name=%s, parent_id=%s",
            updated_department.id,
            updated_department.name,
            updated_department.parent_id,
        )

        return updated_department

    async def delete_department(
        self,
        department_id: int,
        mode: DeleteDepartmentMode,
        reassign_to_department_id: int | None,
    ) -> None:
        logger.info(
            "Deleting department: department_id=%s, mode=%s, "
            "reassign_to_department_id=%s",
            department_id,
            mode,
            reassign_to_department_id,
        )

        department = await self._department_repository.get_department_by_id(
            department_id,
        )

        if department is None:
            logger.warning(
                "Department not found for delete: department_id=%s",
                department_id,
            )
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Подразделение не найдено.",
            )

        if mode == DeleteDepartmentMode.reassign:
            if reassign_to_department_id is None:
                logger.warning(
                    "Reassign target was not provided: department_id=%s",
                    department_id,
                )
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=(
                        "Для режима reassign нужно указать "
                        "reassign_to_department_id."
                    ),
                )

            target_department_id: int = reassign_to_department_id

            if target_department_id == department_id:
                logger.warning(
                    "Cannot reassign employees to deleted department: "
                    "department_id=%s",
                    department_id,
                )
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Нельзя перевести сотрудников в удаляемое подразделение.",
                )

            target_department = await self._department_repository.get_department_by_id(
                target_department_id,
            )

            if target_department is None:
                logger.warning(
                    "Target department for reassign not found: "
                    "target_department_id=%s",
                    target_department_id,
                )
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Подразделение для перевода сотрудников не найдено.",
                )

            department_ids = await self._collect_subtree_department_ids(
                department_id,
            )

            if target_department_id in department_ids:
                logger.warning(
                    "Cannot reassign employees to department inside deleted subtree: "
                    "department_id=%s, target_department_id=%s",
                    department_id,
                    target_department_id,
                )
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=(
                        "Нельзя перевести сотрудников в подразделение, "
                        "которое будет удалено."
                    ),
                )

            try:
                await self._employee_repository.reassign_employees(
                    from_department_ids=department_ids,
                    to_department_id=target_department_id,
                )
            except IntegrityError as exc:
                logger.exception(
                    "Failed to reassign employees before department delete: "
                    "department_id=%s, target_department_id=%s",
                    department_id,
                    target_department_id,
                )
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Не удалось перевести сотрудников перед удалением.",
                ) from exc

            logger.info(
                "Employees reassigned before department delete: "
                "department_id=%s, target_department_id=%s",
                department_id,
                target_department_id,
            )

        try:
            await self._department_repository.delete_department(department)
        except IntegrityError as exc:
            logger.exception(
                "Failed to delete department: department_id=%s",
                department_id,
            )
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Не удалось удалить подразделение.",
            ) from exc

        logger.info(
            "Department deleted: department_id=%s, mode=%s",
            department_id,
            mode,
        )

    async def _build_department_tree(
        self,
        department: Department,
        depth: int,
        include_employees: bool,
    ) -> DepartmentDetailRead:
        employees: list[EmployeeRead] = []

        if include_employees:
            employee_models = (
                await self._employee_repository.get_employees_by_department_id(
                    department.id,
                )
            )
            employees = [
                EmployeeRead.model_validate(employee)
                for employee in employee_models
            ]

        children: list[DepartmentDetailRead] = []

        if depth > 0:
            child_departments = await self._department_repository.get_children(
                department.id,
            )

            children = [
                await self._build_department_tree(
                    department=child,
                    depth=depth - 1,
                    include_employees=include_employees,
                )
                for child in child_departments
            ]

        return DepartmentDetailRead(
            department=DepartmentRead.model_validate(department),
            employees=employees,
            children=children,
        )

    async def _is_department_in_subtree(
        self,
        department_id: int,
        possible_child_id: int,
    ) -> bool:
        current = await self._department_repository.get_department_by_id(
            possible_child_id,
        )

        while current is not None:
            if current.id == department_id:
                return True

            if current.parent_id is None:
                return False

            current = await self._department_repository.get_department_by_id(
                current.parent_id,
            )

        return False

    async def _collect_subtree_department_ids(
        self,
        department_id: int,
    ) -> list[int]:
        department_ids = [department_id]

        children = await self._department_repository.get_children(
            department_id,
        )

        for child in children:
            child_department_ids = await self._collect_subtree_department_ids(
                child.id,
            )
            department_ids.extend(child_department_ids)

        return department_ids