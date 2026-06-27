import enum
from datetime import datetime
from typing import Any

from sqlalchemy import JSON, Column, DateTime, Enum, ForeignKey, String, Table, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


class AssetStatus(str, enum.Enum):
    active = "active"
    stale = "stale"
    archived = "archived"


class AssetType(str, enum.Enum):
    domain = "domain"
    subdomain = "subdomain"
    ip_address = "ip_address"
    service = "service"
    certificate = "certificate"
    technology = "technology"


asset_relationships = Table(
    "asset_relationships",
    Base.metadata,
    Column("parent_id", String, ForeignKey("assets.id", ondelete="CASCADE"), primary_key=True),
    Column("child_id", String, ForeignKey("assets.id", ondelete="CASCADE"), primary_key=True),
    Column("relationship_type", String, nullable=False),
)


class Asset(Base):
    __tablename__ = "assets"

    id: Mapped[str] = mapped_column(String(length=64), primary_key=True)
    type: Mapped[AssetType] = mapped_column(Enum(AssetType), nullable=False)
    value: Mapped[str] = mapped_column(String(length=512), nullable=False, index=True)
    status: Mapped[AssetStatus] = mapped_column(Enum(AssetStatus), nullable=False, default=AssetStatus.active)
    first_seen: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    last_seen: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    source: Mapped[str] = mapped_column(String(length=128), nullable=False)
    tags: Mapped[Any] = mapped_column(JSON, default=list)
    metadata_: Mapped[Any] = mapped_column(JSON, default=dict)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    parents: Mapped[list["Asset"]] = relationship(
        "Asset",
        secondary=asset_relationships,
        primaryjoin=id == asset_relationships.c.child_id,
        secondaryjoin=id == asset_relationships.c.parent_id,
        back_populates="children",
        cascade="all",
    )
    children: Mapped[list["Asset"]] = relationship(
        "Asset",
        secondary=asset_relationships,
        primaryjoin=id == asset_relationships.c.parent_id,
        secondaryjoin=id == asset_relationships.c.child_id,
        back_populates="parents",
        cascade="all",
    )
