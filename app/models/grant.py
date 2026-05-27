import uuid
from datetime import datetime

from sqlalchemy import (
    ForeignKey,
    DateTime,
    Enum,
    Index,
)

from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import text

from app.db.base import Base
from app.models.enums import PermissionEnum


class Grant(Base):

    __tablename__ = "grants"

    __table_args__ = (
        Index(
            "unique_active_grant",
            "document_id",
            "grantee_id",
            unique=True,
            postgresql_where=text("revoked_at IS NULL")
        ),
        {"schema": "grants_svc"}
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    document_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("grants_svc.documents.id"),
        nullable=False,
    )

    grantee_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("grants_svc.users.id"),
        nullable=False,
    )

    created_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("grants_svc.users.id"),
        nullable=False,
    )

    permission: Mapped[PermissionEnum] = mapped_column(
        Enum(PermissionEnum),
        nullable=False,
    )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    revoked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
    )