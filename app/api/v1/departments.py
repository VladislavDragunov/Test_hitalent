from fastapi import APIRouter, Path, Query, Response, status

from app.dependencies.departments import DepartmentServiceDep
from app.schemas.departments import (
    DepartmentCreate,
    DepartmentDetailRead,
    DepartmentRead,
    DepartmentUpdate,
    DeleteDepartmentMode,
)
from app.schemas.employees import EmployeeCreate, EmployeeRead

router = APIRouter(
    prefix="/departments",
    tags=["Departments"],
)


@router.post(
    "/",
    response_model=DepartmentRead,
    status_code=status.HTTP_201_CREATED,
    summary="Создать подразделение",
)
async def create_department(
    department_data: DepartmentCreate,
    service: DepartmentServiceDep,
):
    """
    Создаёт новое подразделение.

    Если `parent_id` не передан или равен `null`, подразделение будет создано
    как корневое. В пределах одного родительского подразделения название
    должно быть уникальным.
    """
    return await service.create_department(department_data)



@router.post(
    "/{department_id}/employees/",
    response_model=EmployeeRead,
    status_code=status.HTTP_201_CREATED,
    summary="Создать сотрудника в подразделении",
)
async def create_employee(
    employee_data: EmployeeCreate,
    service: DepartmentServiceDep,
    department_id: int = Path(..., gt=0),
):
    """
    Создаёт сотрудника в указанном подразделении.

    `department_id` берётся из URL. Если подразделение не существует,
    будет возвращена ошибка 404.
    """
    return await service.create_employee(
        department_id=department_id,
        employee_data=employee_data,
    )




@router.get(
    "/{department_id}",
    response_model=DepartmentDetailRead,
    summary="Получить подразделение с сотрудниками и поддеревом",
)
async def get_department(
    service: DepartmentServiceDep,
    department_id: int = Path(..., gt=0),
    depth: int = Query(default=1, ge=0, le=5),
    include_employees: bool = Query(default=True),
):
    """
    Возвращает подразделение, его сотрудников и дочерние подразделения.

    `depth` задаёт глубину вложенных подразделений.
    Максимальное значение — 5.
    """
    return await service.get_department_detail(
        department_id=department_id,
        depth=depth,
        include_employees=include_employees,
    )


@router.patch(
    "/{department_id}",
    response_model=DepartmentRead,
    summary="Обновить подразделение",
)
async def update_department(
    department_data: DepartmentUpdate,
    service: DepartmentServiceDep,
    department_id: int = Path(..., gt=0),
) -> DepartmentRead:
    """
    Обновляет название подразделения или его родителя.

    Нельзя сделать подразделение родителем самого себя.
    Нельзя переместить подразделение внутрь его собственного поддерева.
    """
    return await service.update_department(
        department_id=department_id,
        department_data=department_data,
    )




@router.delete(
    "/{department_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить подразделение",
)
async def delete_department(
    service: DepartmentServiceDep,
    department_id: int = Path(..., gt=0),
    mode: DeleteDepartmentMode = Query(default=DeleteDepartmentMode.cascade),
    reassign_to_department_id: int | None = Query(default=None, gt=0),
) -> Response:
    """
    Удаляет подразделение.

    В режиме `cascade` подразделение удаляется вместе с дочерними
    подразделениями и сотрудниками.

    В режиме `reassign` сотрудники удаляемого подразделения и его поддерева
    переводятся в `reassign_to_department_id`, после чего подразделение
    удаляется.
    """
    await service.delete_department(
        department_id=department_id,
        mode=mode,
        reassign_to_department_id=reassign_to_department_id,
    )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
