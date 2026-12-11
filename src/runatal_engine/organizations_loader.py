
import sqlite3
from pathlib import Path

from .models import Rune


def load_runes(database: str | Path) -> set[Rune]:
    runes: set[Rune] = set()

    with sqlite3.connect(database) as connection:
        organizations = connection.execute(
            """
            SELECT company_id, canonical_name, normalized_canonical_name
            FROM company_entities
            WHERE canonical_name <> '' AND enabled = 1
            """
        )
        for entity_id, canonical_name, normalized_name in organizations:
            runes.add(
                Rune(
                    id=entity_id,
                    keyword=normalized_name,
                    canonical_name=canonical_name,
                    rune_type="organization",
                    match_kind="hard",
                    is_alias=False,
                )
            )

        hard_aliases = connection.execute(
            """
            SELECT alias.normalized_alias, entity.canonical_name, entity.company_id
            FROM company_aliases AS alias
            JOIN company_entities AS entity
            ON entity.company_id = alias.company_id
            WHERE alias.enabled = 1
            AND entity.enabled = 1
            AND alias.match_kind = 'hard'
            """
        )
        for normalized_alias, canonical_name, entity_id in hard_aliases:
            runes.add(
                Rune(
                    id=entity_id,
                    keyword=normalized_alias,
                    canonical_name=canonical_name,
                    rune_type="organization",
                    match_kind="hard",
                    is_alias=True,
                )
            )

        contextual_aliases = connection.execute(
            """
            SELECT DISTINCT company_id, normalized_alias
            FROM company_aliases
            WHERE enabled = 1 AND match_kind = 'contextual'
            """
        )
        for entity_id, normalized_alias in contextual_aliases:
            runes.add(
                Rune(
                    id=entity_id,
                    keyword=normalized_alias,
                    canonical_name=normalized_alias,
                    rune_type="organization",
                    match_kind="contextual",
                    is_alias=True,
                )
            )

    return runes