import json
import sqlite3
import sys
import unicodedata
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

from midgard_engine.midgard import Midgard
from odin_engine.odin import Odin
from runatal_engine.models import RuneMatch
from runatal_engine.runatal import Runatal
from skald_engine.skald import SkaldMatch, Skald
from collections import defaultdict
from typing import Any

SRC_DIR = Path(__file__).resolve().parents[1]


DATABASE = Path(__file__).resolve().parents[1] / "Mimisbrunnr" / "articles.db"


@dataclass(frozen=True)
class Article:
    id: int
    external_id: str
    title: str
    description: str | None
    body: str
    url: str
    authors: str
    language: str
    published_at: str | None

    def text(self) -> str:
        content = self.body or self.description or ""
        return unicodedata.normalize("NFKC", f"{self.title} {content}")


def load_articles(connection, limit: int | None = None):
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            """
            SELECT id, external_id, title, description, body, url, authors, language, published_at
            FROM articles
            LIMIT ?
            """,
            (-1 if limit is None else limit,),
        )
        for row in rows:
            yield Article(
                id=row["id"],
                external_id=row["external_id"],
                title=row["title"],
                description=row["description"],
                body=row["body"],
                url=row["url"],
                authors=row["authors"],
                language=row["language"],
                published_at=row["published_at"],
            )


def run(database: str | Path = DATABASE, limit: int | None = 100):
    runatal = Runatal()
    skald = Skald()
    midgard = Midgard()
    odin = Odin()

    with sqlite3.connect(database) as connection:
        for article in load_articles(connection, limit):

            matches = runatal.find(article.text())
            predictions = skald.predict(article.text()) 

            nodes = midgard.resolve(matches, predictions)

            judgments = odin.judge(nodes)

            labels: dict[str, list[int]] = {}

            for judgment in judgments or []:
                if not judgment.judgement:
                    continue

                entity = judgment.node.entity
                ids = labels.setdefault(entity.location_type, [])
                if entity.location_id not in ids:
                    ids.append(entity.location_id)

            connection.execute("UPDATE articles_labeled SET labels = ? WHERE id = ?", (json.dumps(labels), article.id))
            connection.commit()

            print_result(article, nodes, judgments)
            yield article, judgments


def print_result(article: Article, nodes: dict[int, Any], judgments: list[Any] | None) -> None:
    text = article.text()

    print()
    print(f"[{article.id}] {article.title}")
    print(article.url)

    judged_by_id = {judgment.node.entity.location_id: judgment for judgment in judgments or []}
    true_count = sum(1 for judgment in judged_by_id.values() if judgment.judgement)
    print(f"{len(nodes)} location nodes | {true_count} true | {len(judged_by_id) - true_count} false")

    def chain_ids(start_id: int) -> list[int]:
        ids: list[int] = []
        seen: set[int] = set()
        current: int | None = start_id
        while current is not None and current not in seen:
            seen.add(current)
            ids.append(current)
            node = nodes.get(current)
            if node is None:
                break
            current = node.entity.parent_location_id
        ids.reverse()
        return ids

    def marker(location_id: int) -> str:
        judgment = judged_by_id.get(location_id)
        if judgment is None:
            return "\u00b7"                              # implied, never judged
        return "\u2713" if judgment.judgement else "\u2717"

    def chain_line(ids: list[int]) -> str:
        parts = []
        for location_id in ids:
            node = nodes.get(location_id)
            name = node.entity.canonical_name if node is not None else f"#{location_id}"
            parts.append(f"{marker(location_id)} {name}")
        return " -> ".join(parts)

    def evidence_lines(judgment: Any) -> list[str]:
        node = judgment.node
        lines: list[str] = []

        if node.runatal_evidence:
            counts: dict[tuple[str, str], int] = {}
            order: list[tuple[str, str]] = []
            for match in sorted(node.runatal_evidence, key=lambda match: match.start):
                mention = " ".join(text[match.start:match.stop].split())
                key = (mention, match.rune.match_kind)
                if key not in counts:
                    counts[key] = 0
                    order.append(key)
                counts[key] += 1
            rendered = [
                f"'{mention}' ({kind})" + (f" x{counts[(mention, kind)]}" if counts[(mention, kind)] > 1 else "")
                for mention, kind in order
            ]
            lines.append("runatal: " + ", ".join(rendered))

        if node.skald_evidence:
            counts: dict[str, int] = {}
            order: list[str] = []
            for match in sorted(node.skald_evidence, key=lambda match: match.start):
                mention = " ".join(text[match.start:match.stop].split())
                if mention not in counts:
                    counts[mention] = 0
                    order.append(mention)
                counts[mention] += 1
            rendered = [
                f"'{mention}'" + (f" x{counts[mention]}" if counts[mention] > 1 else "")
                for mention in order
            ]
            lines.append("skald: " + ", ".join(rendered))

        return lines

    chains = {location_id: chain_ids(location_id) for location_id in judged_by_id}
    ancestor_ids = {location_id for ids in chains.values() for location_id in ids[:-1]}
    terminals = [location_id for location_id in chains if location_id not in ancestor_ids]

    def by_name(location_id: int) -> str:
        return nodes[location_id].entity.normalized_canonical_name

    for heading, want in (("true", True), ("false", False)):
        selected = sorted(
            (location_id for location_id in terminals if judged_by_id[location_id].judgement is want),
            key=by_name,
        )
        if not selected:
            continue

        print()
        print(f"  {heading}")
        for location_id in selected:
            judgment = judged_by_id[location_id]
            entity = judgment.node.entity

            print()
            print(f"    {chain_line(chains[location_id])}")
            print(f"      {entity.canonical_name} [{entity.location_type}] #{location_id}")
            print(f"      reason: {', '.join(judgment.reason) or '-'}")
            for line in evidence_lines(judgment):
                print(f"      {line}")
def get_articles():
    with closing(sqlite3.connect(DATABASE)) as connection:
        connection.row_factory = sqlite3.Row

        articles = []
        for row in connection.execute("SELECT * FROM articles_labeled WHERE labels IS NOT NULL ORDER BY id"):
            article = dict(row)
            article["labels"] = json.loads(article["labels"])
            article["locations"] = []

            for ids in article["labels"].values():
                for location_id in ids:
                    entity = connection.execute(
                        """
                        SELECT location_id, canonical_name, normalized_canonical_name, location_type, country_code, parent_location_id
                        FROM location_entities
                        WHERE location_id = ?
                        """,
                        (location_id,),
                    ).fetchone()
                    if entity is not None:
                        article["locations"].append(dict(entity))

            articles.append(article)

        locations: dict[int, list[dict[str, Any]]] = defaultdict(list)
        for article in articles:
            for location in article["locations"]:
                locations[location["canonical_name"]].append(article)

    return articles, locations

# eventually will need two datasets, non enabled for runatal enabled for midgard
if __name__ == "__main__":
    for article, judgements in run():
        pass
