from __future__ import annotations

from pathlib import Path

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

SRC_DIR = Path(__file__).resolve().parents[1]
FINAL_DB = SRC_DIR / "Mimisbrunnr" / "edda" / "final_db.db"
ARTICLES_DB = SRC_DIR / "Mimisbrunnr" / "articles.db"


def get_engine(database: str | Path = FINAL_DB, *, echo: bool = False) -> Engine:
    return create_engine(f"sqlite:///{Path(database).resolve()}", echo=echo)


def get_session(database: str | Path = FINAL_DB, *, echo: bool = False) -> Session:
    return Session(get_engine(database, echo=echo))


def session_factory(database: str | Path = FINAL_DB, *, echo: bool = False) -> sessionmaker[Session]:
    return sessionmaker(bind=get_engine(database, echo=echo), expire_on_commit=False)
