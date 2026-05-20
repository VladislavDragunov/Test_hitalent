from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import String, Date, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.mixins import IntPKMixin, CreatedAtMixin

if TYPE_CHECKING:
    from app.models.department import Department


class Employee(IntPKMixin, CreatedAtMixin, Base):
    __tablename__ = "employees"

    department_id: Mapped[int] = mapped_column(
        ForeignKey("departments.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    full_name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    position: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    hired_at: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
    )

    department: Mapped["Department"] = relationship(
        "Department",
        back_populates="employees",
    )
