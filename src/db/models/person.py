
from __future__ import annotations

from sqlalchemy import ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class PersonEntity(Base):
    __tablename__ = "person_entities"

    person_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    canonical_name: Mapped[str] = mapped_column(Text)
    normalized_canonical_name: Mapped[str] = mapped_column(Text)
    qid: Mapped[str] = mapped_column(Text)
    description: Mapped[str | None] = mapped_column(Text)

    aliases: Mapped[list[PersonAlias]] = relationship(back_populates="person")
    companies: Mapped[list["CompanyPerson"]] = relationship("CompanyPerson", back_populates="person")


class PersonAlias(Base):
    __tablename__ = "person_aliases"

    person_alias_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    person_id: Mapped[int] = mapped_column(ForeignKey("person_entities.person_id"))
    alias: Mapped[str] = mapped_column(Text)
    normalized_alias: Mapped[str] = mapped_column(Text)
    match_kind: Mapped[str] = mapped_column(Text)

    person: Mapped[PersonEntity] = relationship(back_populates="aliases")
