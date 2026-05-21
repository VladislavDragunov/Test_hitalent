from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.employees import EmployeeRead


class DeleteDepartmentMode(StrEnum):
    cascade = "cascade"
    reassign = "reassign"


class DepartmentBase(BaseModel):
    name: str = Field(
        ...,
        description="Название подразделения. Не должно быть пустым.",
        examples=["IT"],
        min_length=1,
        max_length=200,
    )


class DepartmentCreate(DepartmentBase):
    parent_id: int | None = Field(
        default=None,
        description=(
            "ID родительского подразделения. "
            "Если null или поле не передано, подразделение будет корневым."
        ),
        examples=[1],
    )

    @field_validator("name")
    @classmethod
    def strip_not_empty(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Название подразделения не должно быть пустым")

        return value


class DepartmentUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        description=(
            "Новое название подразделения. "
            "Если поле не передано, название не изменяется."
        ),
        examples=["Finance"],
        min_length=1,
        max_length=200,
    )

    parent_id: int | None = Field(
        default=None,
        description=(
            "Новый ID родительского подразделения. "
            "Если передать null, подразделение станет корневым."
        ),
        examples=[2],
    )

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str | None) -> str | None:
        if value is None:
            return value

        value = value.strip()

        if not value:
            raise ValueError("Название подразделения не должно быть пустым")

        return value


class DepartmentRead(DepartmentBase):
    id: int = Field(
        ...,
        description="Уникальный идентификатор подразделения.",
        examples=[1],
    )

    parent_id: int | None = Field(
        default=None,
        description="ID родительского подразделения. Для корневого подразделения — null.",
        examples=[None],
    )

    created_at: datetime = Field(
        ...,
        description="Дата и время создания подразделения.",
        examples=["2026-05-20T15:30:00Z"],
    )

    model_config = ConfigDict(from_attributes=True)


class DepartmentDetailRead(BaseModel):
    department: DepartmentRead = Field(
        ...,
        description="Информация о текущем подразделении.",
    )

    employees: list[EmployeeRead] = Field(
        default_factory=list,
        description=(
            "Список сотрудников текущего подразделения. "
            "Если include_employees=false, список будет пустым."
        ),
    )

    children: list["DepartmentDetailRead"] = Field(
        default_factory=list,
        description="Дочерние подразделения до указанной глубины.",
    )