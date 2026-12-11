"""ORM models, one module per table type."""

from .article import Article
from .base import Base
from .company import CompanyAlias, CompanyEntity, CompanyPerson
from .government import GovernmentAlias, GovernmentEntity
from .location import LocationAlias, LocationEntity
from .person import PersonAlias, PersonEntity

__all__ = [
    "Article",
    "Base",
    "CompanyAlias",
    "CompanyEntity",
    "CompanyPerson",
    "GovernmentAlias",
    "GovernmentEntity",
    "LocationAlias",
    "LocationEntity",
    "PersonAlias",
    "PersonEntity",
]
