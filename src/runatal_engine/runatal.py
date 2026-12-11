
import re
from pathlib import Path

import ahocorasick

from . import government_loader, location_loader, organizations_loader, persons_loader
from .models import KeywordEntry, Rune, RuneMatch

DEFAULT_DATABASE = (Path(__file__).resolve().parents[1] / "Mimisbrunnr" / "edda" / "final_db.db")

US_PATTERN = re.compile(r"(?<!\w)(?:US|[Uu]\.[Ss]\.)(?!\w)")


def normalize(text: str) -> str:
    return normalize_with_offsets(text)[0]


def normalize_with_offsets(text: str) -> tuple[str, list[int]]:
    normalized: list[str] = []
    offsets: list[int] = []
    separator_index: int | None = None

    for source_index, character in enumerate(text):
        for normalized_character in character.lower():
            if normalized_character == ".":
                continue

            if normalized_character.isspace() or not (normalized_character.isalnum() or normalized_character == "_"):
                if normalized and separator_index is None:
                    separator_index = source_index
                continue

            if separator_index is not None:
                normalized.append(" ")
                offsets.append(separator_index)
                separator_index = None

            normalized.append(normalized_character)
            offsets.append(source_index)

    return "".join(normalized), offsets


def load_runes(database: str | Path) -> set[Rune]:
    runes: set[Rune] = set()
    for loader in (location_loader, government_loader, organizations_loader, persons_loader):
        runes.update(loader.load_runes(database))
    return runes


def build_automaton(database: str | Path) -> ahocorasick.Automaton:
    runes_by_keyword: dict[str, set[Rune]] = {}

    for rune in load_runes(database):
        keyword = normalize(rune.keyword)
        if keyword:
            runes_by_keyword.setdefault(keyword, set()).add(rune)

    automaton = ahocorasick.Automaton()
    for keyword, runes in runes_by_keyword.items():
        automaton.add_word(keyword, KeywordEntry(keyword, frozenset(runes)))
    automaton.make_automaton()
    return automaton


def drop_shorter_overlaps(matches: set[RuneMatch]) -> set[RuneMatch]:
    kept: set[RuneMatch] = set()

    for match in matches:
        overlaps_a_longer_match = False

        for other in matches:
            if other.rune.rune_type != match.rune.rune_type:
                continue

            overlaps = other.start < match.stop and match.start < other.stop
            other_match_is_longer = (other.stop - other.start) > (match.stop - match.start)

            if overlaps and other_match_is_longer:
                overlaps_a_longer_match = True
                break

        if overlaps_a_longer_match:
            continue

        kept.add(match)

    return kept


class Runatal:
    def __init__(self, database: str | Path | None = None, longest_match_only: bool = True) -> None:
        self.database = Path(database) if database else DEFAULT_DATABASE
        self.longest_match_only = longest_match_only
        self._automaton = build_automaton(self.database)

    def find(self, text: str) -> set[RuneMatch]:
        normalized_text, offsets = normalize_with_offsets(text)
        matches: set[RuneMatch] = set()

        for match_end, entry in self._automaton.iter(normalized_text):
            match_start = match_end - len(entry.keyword) + 1
            match_stop = match_end + 1

            # Not an individual word
            if match_start > 0 and normalized_text[match_start - 1] != " ":
                continue

            # Not an individual word
            if match_stop < len(normalized_text) and normalized_text[match_stop] != " ":
                continue

            # us edgecase
            if entry.keyword == "us" and not US_PATTERN.search(text):
                continue

            original_start = offsets[match_start]
            original_stop = offsets[match_end] + 1

            for rune in entry.runes:
                matches.add(RuneMatch(entry.keyword, rune, original_start, original_stop))

        return drop_shorter_overlaps(matches) if self.longest_match_only else matches
