from datetime import datetime, UTC

from sqlalchemy import func, DateTime
from sqlalchemy.orm import Mapped, mapped_column


class IntPKMixin:
    id: Mapped[int] = mapped_column(primary_key=True)


class CreatedAtMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
        server_default=func.now(),
    )
