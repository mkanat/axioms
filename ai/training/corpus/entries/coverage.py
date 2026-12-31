"""Count available checks on the same spelling across senses, before any corpus tests."""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from itertools import groupby, starmap
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.entries.lookup import connect

if TYPE_CHECKING:
    import sqlite3
    from collections.abc import Iterator

SQL = """
SELECT x.entry, e.head, x.sense, s.glosses, x.kind, x.text, x.reference, x.offsets
FROM examples AS x JOIN senses AS s USING(entry, sense)
JOIN entries AS e ON e.id = x.entry
WHERE e.source='' AND x.kind IN ('quotation','example') AND s.glosses <> '[]'
ORDER BY x.entry,x.sense,x.ordinal
"""


class Example(NamedTuple):
    """One example with a nonempty gloss list and a reported type."""

    entry: int
    head: str
    sense: int
    glosses: str
    kind: str
    text: str
    source: str
    offsets: str

    def exact(self) -> bool:
        """Require one valid marked span equal to the entire alphabetic spelling."""
        spans: list[list[int]] = json.loads(self.offsets)
        if len(spans) != 1 or not self.head.isalpha():
            return False
        a, b = spans[0]
        return 0 <= a < b <= len(self.text) and self.text[a:b] == self.head


def supports(items: list[Example]) -> Iterator[str]:
    """Count available materials within one sense. Do not merge repeated definitions."""
    given = {i.text for i in items if i.kind == "example"}
    cited = [i for i in items if i.kind == "quotation" and i.source]
    texts = {i.text for i in cited}
    if given:
        yield "example"
        if len(given) > 1:
            yield "two_examples"
    if texts:
        yield "quotation"
        if len(texts) > 1 and len({i.source for i in cited}) > 1:
            yield "two_references"
    if len(given | texts) > 1:
        yield "two_texts"
        if given and texts:
            yield "both"


def inventory(db: sqlite3.Connection) -> None:
    """Count entries and distinct heads with multiple distinct gloss lists."""
    probes: dict[str, set[tuple[int, int]]] = defaultdict(set)
    for kind, entry, sense in db.execute(
        """
        SELECT r.kind, r.entry, r.sense FROM relations AS r JOIN entries AS e ON r.entry=e.id
        WHERE r.source='' AND e.source='' AND r.sense >= 0 AND r.kind IN ('synonyms','antonyms')
            AND r.target <> '' AND r.target <> e.head
        """
    ):
        probes[kind].add((entry, sense))
    heads: dict[tuple[str, str], set[str]] = defaultdict(set)
    entries: Counter[tuple[str, str]] = Counter()
    rows = starmap(Example, db.execute(SQL))
    for entry, group in groupby(rows, key=lambda e: e.entry):
        glosses: dict[tuple[str, str], set[str]] = defaultdict(set)
        head = ""
        for sense, subset in groupby(group, key=lambda e: e.sense):
            kept = [item for item in subset if item.exact()]
            if not kept:
                continue
            head = kept[0].head
            flags = [
                "any",
                *(kind for kind, pairs in probes.items() if (entry, sense) in pairs),
            ]
            for mode in supports(kept):
                for flag in flags:
                    glosses[(mode, flag)].add(kept[0].glosses)
        for panel, values in glosses.items():
            if len(values) >= 2:
                entries[panel] += 1
                heads[panel].add(head)
    print("available link entries heads")
    for key, count in sorted(entries.items()):
        print(*key, count, len(heads[key]))


if __name__ == "__main__":
    with connect() as connection:
        inventory(connection)
