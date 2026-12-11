
import sqlite3
from pathlib import Path

from .models import Rune


def load_runes(database: str | Path) -> set[Rune]:
    runes: set[Rune] = set()

    with sqlite3.connect(database) as connection:
        locations = connection.execute(
            """
            SELECT location_id, canonical_name, normalized_canonical_name
            FROM location_entities
            WHERE canonical_name <> '' AND enabled = 1
            """
        )
        for entity_id, canonical_name, normalized_name in locations:
            runes.add(
                Rune(
                    id=entity_id,
                    keyword=normalized_name,
                    canonical_name=canonical_name,
                    rune_type="location",
                    match_kind="hard",
                    is_alias=False,
                )
            )

        hard_aliases = connection.execute(
            """
            SELECT alias.normalized_alias, entity.canonical_name, entity.location_id
            FROM location_aliases AS alias
            JOIN location_entities AS entity
            ON entity.location_id = alias.location_id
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
                    rune_type="location",
                    match_kind="hard",
                    is_alias=True,
                )
            )

        contextual_aliases = connection.execute(
            """
            SELECT DISTINCT location_id, normalized_alias
            FROM location_aliases
            WHERE enabled = 1 AND match_kind = 'contextual'
            """
        )
        for entity_id, normalized_alias in contextual_aliases:
            runes.add(
                Rune(
                    id=entity_id,
                    keyword=normalized_alias,
                    canonical_name=normalized_alias,
                    rune_type="location",
                    match_kind="contextual",
                    is_alias=True,
                )
            )

    return runes