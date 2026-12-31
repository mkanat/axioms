"""Assemble examples and their eligibility metadata only after the table is fixed."""

from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from itertools import groupby, starmap
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import QUOTES
from ai.training.corpus.entries.lookup import connect
from ai.training.corpus.entries.markup.uses import OUTPUT
from ai.training.corpus.entries.prepare import DEST
from ai.training.corpus.pg19 import TOKEN
from ai.training.lexicon.observations.senses.propose import frames, proposals, word
from ai.training.lexicon.observations.senses.screen import WORK
from ai.training.lexicon.observations.senses.training import TRAIN

if TYPE_CHECKING:
    import sqlite3
    from collections.abc import Iterator

type Key = tuple[int, int]
type Usage = set[tuple[int, int, int]]
type Targets = dict[Key, set[str]]

SQL = """
SELECT x.entry, x.sense, x.ordinal, e.head, s.glosses, x.kind, x.text, x.reference, x.offsets
FROM examples x JOIN entries e ON x.entry=e.id JOIN senses s USING(entry, sense)
WHERE e.source='' AND s.glosses<>'[]'
  AND ((x.kind='example' AND x.reference='') OR (x.kind='quotation' AND x.reference<>''))
ORDER BY x.entry, x.sense, x.ordinal
"""


def digest(*parts: int | str) -> str:
    """Use reproducible priorities unrelated to the positional scores."""
    return hashlib.sha256(json.dumps(parts, ensure_ascii=False).encode()).hexdigest()


def links(db: sqlite3.Connection) -> Targets:
    """For each spelling retain a partner only if it names exactly one sense."""
    edges: defaultdict[tuple[str, str], set[Key]] = defaultdict(set)
    blocked: set[tuple[str, str]] = set()
    sql = """
    SELECT e.head, r.target, r.kind, r.entry, r.sense
    FROM relations r JOIN entries e ON e.id=r.entry
    WHERE e.source='' AND r.source='' AND r.kind IN ('synonyms','antonyms')
    """
    for x, y, kind, entry, sense in db.execute(sql):
        if x == y or not word(x) or not word(y):
            continue
        if kind == "antonyms":
            blocked.add((x, y))
        elif sense >= 0:
            edges[(x, y)].add((entry, sense))
    targets: Targets = {}
    for pair, senses in edges.items():
        if pair not in blocked and len(senses) == 1:
            (key,) = senses
            targets.setdefault(key, set()).add(pair[1])
    return targets


def literal() -> Usage:
    """Use the exact span confirmations from the separate markup check."""
    found: Usage = set()
    with (DEST / OUTPUT).open(encoding="utf-8") as f:
        for line in f:
            entry, sense, ordinal, *_, good = map(int, line.split())
            if good:
                found.add((entry, sense, ordinal))
    return found


class Example(NamedTuple):
    """One eligible text with only the identifiers needed for replication."""

    entry: int
    sense: int
    ordinal: int
    head: str
    gloss: str
    kind: str
    reference: str
    tokens: list[str]
    pivot: int
    exact: bool
    marker: bool
    menu: list[str]

    @property
    def key(self) -> Key:
        """The sense identifier inside this extraction."""
        return self.entry, self.sense

    @property
    def after(self) -> str:
        """The immediate next spelling, if any. Used only in scoring or eligibility."""
        return self.tokens[self.pivot + 1] if self.pivot + 1 < len(self.tokens) else ""

    def prefix(self) -> bool:
        """Check for a visible alphabetic origin and an eligible continuation."""
        before = self.tokens[max(0, self.pivot - 6) : self.pivot]
        return self.after.isalpha() and any(w.isalpha() for w in before)


class Raw(NamedTuple):
    """One extracted example before token and highlight checks."""

    entry: int
    sense: int
    ordinal: int
    head: str
    gloss: str
    kind: str
    text: str
    reference: str
    offsets: str

    def parse(self, check: Usage, names: Targets) -> Example | None:
        """Require one unambiguous highlighted token and enough nearby evidence."""
        offsets: list[list[int]] = json.loads(self.offsets)
        if len(offsets) != 1 or len(offsets[0]) != 2:
            return None
        start, stop = offsets[0]
        if not (
            0 <= start < stop <= len(self.text)
            and self.text[start:stop].casefold() == self.head
        ):
            return None
        span = self.text[start:stop]
        marked = list(TOKEN.finditer(self.text.translate(QUOTES)))
        tokens = [m.group().casefold() for m in marked]
        if tokens.count(self.head) != 1 or sum(w.isalpha() for w in tokens) < 4:
            return None
        pivot = tokens.index(self.head)
        if marked[pivot].span() != (start, stop):
            return None
        local = tokens[max(0, pivot - 6) : pivot + 7]
        glosses: list[str] = json.loads(self.gloss)
        if sum(w.isalpha() for w in local) < 3 or not any(s.strip() for s in glosses):
            return None
        return Example(
            self.entry,
            self.sense,
            self.ordinal,
            self.head,
            digest(self.gloss),
            self.kind,
            digest(self.reference),
            tokens,
            pivot,
            span == self.head,
            (self.entry, self.sense, self.ordinal) in check,
            sorted(names.get((self.entry, self.sense), ())),
        )


def inventory(db: sqlite3.Connection) -> Iterator[Example]:
    """Keep only material that could contribute to a predeclared comparison."""
    marks = literal()
    targets = links(db)
    discovered = proposals()
    options = set(frames())
    rows = starmap(Raw, db.execute(SQL))
    for _, items in groupby(rows, key=lambda s: s.entry):
        possible: defaultdict[str, list[Example]] = defaultdict(list)
        for raw in items:
            if word(raw.head) and (e := raw.parse(marks, targets)):
                possible[e.kind].append(e)
        for eligible in possible.values():
            if len({e.gloss for e in eligible}) < 2:
                continue
            x = eligible[0].head
            partners = discovered.get(x, {})
            if (
                x in options
                or any(y in partners for e in eligible for y in e.menu)
                or len({e.sense for e in eligible if e.menu}) > 1
            ):
                yield from eligible


def examples() -> Iterator[tuple[int, Example]]:
    """Recover material by row ID without consulting a prediction."""
    with (WORK / "examples.jsonl").open(encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            yield i, Example(*json.loads(line))


def write(db: sqlite3.Connection) -> None:
    """Keep the raw text local. Pass only tokenized rows to the copy screen."""
    if (TRAIN / "positions.bin").stat().st_size != 506535052 * 48:
        raise ValueError("Build the universal book table first")
    count: Counter[str] = Counter()
    heads: defaultdict[str, set[str]] = defaultdict(set)
    with (
        (WORK / "examples.jsonl").open("w", encoding="utf-8") as data,
        (WORK / "examples.tsv").open("w", encoding="utf-8") as rows,
    ):
        for i, example in enumerate(inventory(db), 1):
            count[example.kind] += 1
            heads[example.kind].add(example.head)
            print(json.dumps(example, ensure_ascii=False), file=data)
            print(i, example.pivot, " ".join(example.tokens), sep="\t", file=rows)
    for kind in sorted(count):
        print(kind, count[kind], "examples", len(heads[kind]), "possible heads")


if __name__ == "__main__":
    with connect() as connection:
        write(connection)
