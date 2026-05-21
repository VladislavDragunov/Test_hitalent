from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class EmployeeBase(BaseModel):
    full_name: str = Field(
        ...,
        description="Полное имя сотрудника. Пробелы по краям будут удалены.",
        examples=["Иванов Иван Иванович"],
        min_length=1,
        max_length=200,
    )

    position: str = Field(
        ...,
        description="Должность сотрудника. Пробелы по краям будут удалены.",
        examples=["Developer"],
        min_length=1,
        max_length=200,
    )

    hired_at: date | None = Field(
        default=None,
        description="Дата найма сотрудника. Поле опциональное.",
        examples=["2024-01-15"],
    )


class EmployeeCreate(EmployeeBase):

    @field_validator("full_name", "position")
    @classmethod
    def strip_not_empty(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Поле не должно быть пустым")

        return value

    @field_validator("full_name")
    @classmethod
    def full_name_not_contains_digits(cls, value: str) -> str:
        if any(char.isdigit() for char in value):
            raise ValueError("Полное имя сотрудника не должно содержать цифры")

        return value


class EmployeeRead(EmployeeBase):
    id: int = Field(
        ...,
        description="Уникальный идентификатор сотрудника.",
        examples=[1],
    )

    department_id: int = Field(
        ...,
        description="ID подразделения, к которому относится сотрудник.",
        examples=[1],
    )

    created_at: datetime = Field(
        ...,
        description="Дата и время создания записи о сотруднике.",
        examples=["2026-05-20T15:30:00Z"],
    )

    model_config = ConfigDict(from_attributes=True)
