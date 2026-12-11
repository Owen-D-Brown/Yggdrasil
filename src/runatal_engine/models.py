from dataclasses import dataclass


@dataclass(frozen=True)
class Rune:
    keyword: str
    id: int
    canonical_name: str
    rune_type: str
    match_kind: str
    is_alias: bool


@dataclass(frozen=True)
class KeywordEntry:
    keyword: str
    runes: frozenset[Rune]


@dataclass(frozen=True)
class RuneMatch:
    keyword: str
    rune: Rune
    start: int
    stop: int
