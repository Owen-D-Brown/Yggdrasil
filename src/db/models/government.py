
from __future__ import annotations

from sqlalchemy import ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base
from .location import LocationEntity


class GovernmentEntity(Base):
    __tablename__ = "government_entities"

    government_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    location_id: Mapped[int | None] = mapped_column(ForeignKey("location_entities.location_id"))
    canonical_name: Mapped[str] = mapped_column(Text)
    normalized_canonical_name: Mapped[str] = mapped_column(Text)
    branch: Mapped[str] = mapped_column(Text)

    location: Mapped[LocationEntity | None] = relationship(back_populates="governments")
    aliases: Mapped[list[GovernmentAlias]] = relationship(back_populates="government")


class GovernmentAlias(Base):
    __tablename__ = "government_aliases"

    government_alias_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    government_id: Mapped[int] = mapped_column(ForeignKey("government_entities.government_id"))
    alias: Mapped[str] = mapped_column(Text)
    normalized_alias: Mapped[str] = mapped_column(Text)
    match_kind: Mapped[str] = mapped_column(Text)

    government: Mapped[GovernmentEntity] = relationship(back_populates="aliases")
