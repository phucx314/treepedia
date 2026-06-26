import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base

NodeTypeEnum = Enum("root", "branch", name="node_type")


class Node(Base):
    __tablename__ = "nodes"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True, default=uuid.uuid4
    )
    session_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    parent_node_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("nodes.id", ondelete="SET NULL"), nullable=True, index=True
    )
    source_message_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("messages.id", ondelete="SET NULL"), nullable=True
    )
    type: Mapped[str] = mapped_column(String(50), nullable=False)
    title: Mapped[str] = mapped_column(String(500), nullable=False, default="")
    selected_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    selected_start_offset: Mapped[int | None] = mapped_column(Integer, nullable=True)
    selected_end_offset: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    # Relationships
    session: Mapped["Session"] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "Session", back_populates="nodes"
    )
    parent_node: Mapped["Node | None"] = relationship(
        "Node", remote_side="Node.id", back_populates="child_nodes"
    )
    child_nodes: Mapped[list["Node"]] = relationship(
        "Node", back_populates="parent_node"
    )
    source_message: Mapped["Message | None"] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "Message",
        foreign_keys=[source_message_id],
        back_populates="branched_nodes",
    )
    messages: Mapped[list["Message"]] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "Message",
        primaryjoin="Message.node_id == Node.id",
        back_populates="node",
        cascade="all, delete-orphan",
    )
    ai_runs: Mapped[list["AIRun"]] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "AIRun", back_populates="node", cascade="all, delete-orphan"
    )
