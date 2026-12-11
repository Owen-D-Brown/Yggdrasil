
from __future__ import annotations

from sqlalchemy import ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class LocationEntity(Base):
    __tablename__ = "location_entities"

    location_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    canonical_name: Mapped[str] = mapped_column(Text)
    normalized_canonical_name: Mapped[str] = mapped_column(Text)
    country_code: Mapped[str | None] = mapped_column(Text)
    location_type: Mapped[str] = mapped_column(Text)
    parent_location_id: Mapped[int | None] = mapped_column(ForeignKey("location_entities.location_id"))
    geonames_id: Mapped[int | None] = mapped_column(Integer)

    parent: Mapped[LocationEntity | None] = relationship(back_populates="children", remote_side="LocationEntity.location_id")
    children: Mapped[list[LocationEntity]] = relationship(back_populates="parent")
    aliases: Mapped[list[LocationAlias]] = relationship(back_populates="location")
    governments: Mapped[list["GovernmentEntity"]] = relationship("GovernmentEntity", back_populates="location")


class LocationAlias(Base):
    __tablename__ = "location_aliases"

    location_alias_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    location_id: Mapped[int] = mapped_column(ForeignKey("location_entities.location_id"))
    alias: Mapped[str] = mapped_column(Text)
    normalized_alias: Mapped[str] = mapped_column(Text)
    match_kind: Mapped[str] = mapped_column(Text)

    location: Mapped[LocationEntity] = relationship(back_populates="aliases")
