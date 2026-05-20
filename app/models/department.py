from app.db.base import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.mixins import IntPKMixin, CreatedAtMixin
from sqlalchemy import String, ForeignKey, UniqueConstraint
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.employee import Employee


class Department(IntPKMixin, CreatedAtMixin, Base):
    __tablename__ = 'departments'

    name: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    parent_id: Mapped[int | None] = mapped_column(
        ForeignKey('departments.id', ondelete='CASCADE'),
        index=True,
        nullable=True,
    )

    parent: Mapped['Department | None'] = relationship(
        'Department',
        remote_side='Department.id',
        back_populates='children',
    )
    children: Mapped[list["Department"]] = relationship(
        "Department",
        back_populates="parent",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    employees: Mapped[list["Employee"]] = relationship(
        "Employee",
        back_populates="department",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    __table_args__ = (
        UniqueConstraint(
            "parent_id",
            "name",
            name="uq_departments_parent_id_name",
        ),
    )
