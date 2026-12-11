"""Company tables."""

from __future__ import annotations

from sqlalchemy import ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base


class CompanyEntity(Base):
    __tablename__ = "company_entities"

    company_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    canonical_name: Mapped[str] = mapped_column(Text)
    normalized_canonical_name: Mapped[str] = mapped_column(Text)
    qid: Mapped[str] = mapped_column(Text)

    aliases: Mapped[list[CompanyAlias]] = relationship(back_populates="company")
    people: Mapped[list[CompanyPerson]] = relationship(back_populates="company")


class CompanyAlias(Base):
    __tablename__ = "company_aliases"

    company_alias_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("company_entities.company_id"))
    alias: Mapped[str] = mapped_column(Text)
    normalized_alias: Mapped[str] = mapped_column(Text)
    match_kind: Mapped[str] = mapped_column(Text)

    company: Mapped[CompanyEntity] = relationship(back_populates="aliases")


class CompanyPerson(Base):
    __tablename__ = "company_people"

    company_person_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("company_entities.company_id"))
    person_id: Mapped[int] = mapped_column(ForeignKey("person_entities.person_id"))
    role: Mapped[str] = mapped_column(Text)

    company: Mapped[CompanyEntity] = relationship(back_populates="people")
    person: Mapped["PersonEntity"] = relationship("PersonEntity", back_populates="companies")
