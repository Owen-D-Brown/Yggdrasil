
import sqlite3
from pathlib import Path

from .models import Rune


def load_runes(database: str | Path) -> set[Rune]:
    runes: set[Rune] = set()

    with sqlite3.connect(database) as connection:
        entities = connection.execute(
            """
            SELECT government_id, canonical_name, normalized_canonical_name
            FROM government_entities
            WHERE canonical_name <> '' AND enabled = 1
            """
        )
        for entity_id, canonical_name, normalized_name in entities:
            runes.add(
                Rune(
                    id=entity_id,
                    keyword=normalized_name,
                    canonical_name=canonical_name,
                    rune_type="government",
                    match_kind="hard",
                    is_alias=False,
                )
            )

        hard_aliases = connection.execute(
            """
            SELECT alias.normalized_alias, entity.canonical_name, entity.government_id
            FROM government_aliases AS alias
            JOIN government_entities AS entity
            ON entity.government_id = alias.government_id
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
                    rune_type="government",
                    match_kind="hard",
                    is_alias=True,
                )
            )

        contextual_aliases = connection.execute(
            """
            SELECT DISTINCT government_id, normalized_alias
            FROM government_aliases
            WHERE enabled = 1 AND match_kind = 'contextual'
            """
        )
        for entity_id, normalized_alias in contextual_aliases:
            runes.add(
                Rune(
                    id=entity_id,
                    keyword=normalized_alias,
                    canonical_name=normalized_alias,
                    rune_type="government",
                    match_kind="contextual",
                    is_alias=True,
                )
            )

    return runes