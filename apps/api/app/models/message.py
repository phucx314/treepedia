import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, JSON, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base

MessageRoleEnum = Enum("user", "assistant", "system", name="message_role")


class Message(Base):
    __tablename__ = "messages"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True, default=uuid.uuid4
    )
    session_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    node_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("nodes.id", ondelete="CASCADE"), nullable=False, index=True
    )
    role: Mapped[str] = mapped_column(String(50), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    metadata_: Mapped[dict | None] = mapped_column(
        "metadata", JSON, nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Relationships
    session: Mapped["Session"] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "Session", back_populates="messages"
    )
    node: Mapped["Node"] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "Node",
        foreign_keys=[node_id],
        back_populates="messages",
    )
    branched_nodes: Mapped[list["Node"]] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "Node",
        foreign_keys="Node.source_message_id",
        back_populates="source_message",
    )
