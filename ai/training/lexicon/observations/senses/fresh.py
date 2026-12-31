"""Supply new, text-disjoint material to the two follow-ups before evaluating either."""

from __future__ import annotations

import json
from collections import Counter
from itertools import groupby, product, starmap
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import QUOTES
from ai.training.corpus.entries.lookup import connect
from ai.training.corpus.pg19 import TOKEN
from ai.training.lexicon.observations.senses.assign import Screen, selected
from ai.training.lexicon.observations.senses.cases import (
    SQL,
    Example,
    Raw,
    digest,
    examples,
    links,
    literal,
)
from ai.training.lexicon.observations.senses.propose import frames, word
from ai.training.lexicon.observations.senses.screen import WORK

if TYPE_CHECKING:
    import sqlite3
    from collections.abc import Iterator

    from ai.training.lexicon.observations.senses.cases import Targets, Usage

NEW = WORK / "new"
AUGMENT = WORK / "augment"
ORDER = WORK / "order"
type Segment = tuple[str, ...]


def segments(row: list[str], n: int) -> Iterator[Segment]:
    """Enumerate the consecutive alphabetic tokens regardless of punctuation."""
    yield from (tuple(row[i : i + n]) for i in range(len(row) - n + 1))


def earlier() -> set[Segment]:
    """Do not reuse even the candidate inventory of the earlier study."""
    seen: set[Segment] = set()
    for _, old in examples():
        line = [w for w in old.tokens if w.isalpha()]
        for n in (4, 5, 6):
            seen.update(segments(line, n))
    return seen


def unseen(item: Example, old: set[Segment]) -> bool:
    """Reject any individual reused segment before proposing an example."""
    line = [w for w in item.tokens if w.isalpha()]
    return all(t not in old for t in segments(line, min(6, len(line))))


class Site(NamedTuple):
    """One place to predict per example or one usage in the new sense comparison."""

    panel: str
    index: int
    example: Example

    @property
    def head(self) -> str:
        """The origin to use in the book observations."""
        return self.example.tokens[self.index]

    @property
    def previous(self) -> str:
        """The only other visible token for the continuation."""
        return self.example.tokens[self.index - 1]

    @property
    def priority(self) -> str:
        """A stable ordering based only on record and token identifiers."""
        x = self.example
        return digest("fresh", x.entry, x.sense, x.ordinal, self.index)


class Reader(NamedTuple):
    """Eligibility metadata independent of all scores."""

    old_text: set[Segment]
    old_heads: set[str]
    names: Targets
    marks: Usage
    open_heads: set[str]

    def parse(self, raw: Raw) -> Example | None:
        """Check the one exact highlighted span and screen previously used text."""
        entry = raw.entry
        sense = raw.sense
        if raw.kind == "quotation" and (
            (entry, sense) not in self.names or raw.head in self.old_heads
        ):
            return None
        ranges: list[list[int]] = json.loads(raw.offsets)
        glosses: list[str] = json.loads(raw.gloss)
        if (
            len(ranges) != 1
            or len(ranges[0]) != 2
            or not any(t.strip() for t in glosses)
        ):
            return None
        head = raw.head.casefold()
        marked = list(TOKEN.finditer(raw.text.translate(QUOTES)))
        fixed = [i for i, token in enumerate(marked) if list(token.span()) == ranges[0]]
        if len(fixed) != 1 or marked[fixed[0]].group().casefold() != head:
            return None
        tokens = [s.group().casefold() for s in marked]
        if sum(w.isalpha() for w in tokens) < 4:
            return None
        start, end = ranges[0]
        item = Example(
            entry,
            sense,
            raw.ordinal,
            raw.head,
            digest(raw.gloss),
            raw.kind,
            digest(raw.reference),
            tokens,
            fixed[0],
            raw.text[start:end] == raw.head,
            (entry, sense, raw.ordinal) in self.marks,
            sorted(self.names.get((entry, sense), ())),
        )
        return item if unseen(item, self.old_text) else None

    def partner(self, item: Example) -> bool:
        """Reapply the original token, origin and label conditions for the mixed panel."""
        w = item.head
        center = item.pivot
        local = item.tokens[max(0, center - 6) : center + 7]
        return (
            word(w)
            and w not in self.old_heads
            and bool(item.menu)
            and item.tokens.count(w) == 1
            and sum(x.isalpha() for x in local) >= 3
        )

    def site(self, example: Example) -> Site | None:
        """Keep the highlighted occurrence when eligible, otherwise one other site."""
        tokens = example.tokens
        options: list[Site] = []
        for i in range(1, len(tokens) - 1):
            if not (
                tokens[i] in self.open_heads
                and tokens[i + 1].isalpha()
                and i + 1 != example.pivot
                and any(w.isalpha() for w in tokens[max(0, i - 6) : i])
                and tokens.count(tokens[i]) == 1
            ):
                continue
            if i == example.pivot:
                return Site("head", i, example)
            options.append(Site("other", i, example))
        return min(options, key=lambda s: s.priority, default=None)

    def propose(self, entry: list[Example]) -> Iterator[Site]:
        """Reserve each possible mixed-source pair before any open assignment."""
        usage = [item for item in entry if item.kind == "example"]
        eligible = [item for item in usage if self.partner(item)]
        quotes = [
            item for item in entry if item.kind == "quotation" and self.partner(item)
        ]
        reserved: set[tuple[int, int]] = set()
        for a, b in product(eligible, quotes):
            if a.sense != b.sense and a.gloss != b.gloss:
                reserved.add((a.sense, a.ordinal))
                reserved.add((b.sense, b.ordinal))
        for item in entry:
            if (item.sense, item.ordinal) in reserved:
                yield Site("mixed", item.pivot, item)
            elif item.kind == "example" and (spot := self.site(item)):
                yield spot


def build(db: sqlite3.Connection) -> Iterator[Site]:
    """Provide unique new text without comparing support at the proposed positions."""
    reader = Reader(
        earlier(),
        {w for _, w, _ in selected()},
        links(db),
        literal(),
        {w for w in frames() if word(w)},
    )
    used: set[Segment] = set()
    for _, rows in groupby(starmap(Raw, db.execute(SQL)), key=lambda r: r.entry):
        entry = [item for r in rows if (item := reader.parse(r))]
        for site in reader.propose(entry):
            key = tuple(site.example.tokens)
            if key not in used:
                used.add(key)
                yield site


def sites() -> Iterator[tuple[int, Site]]:
    """Recover the candidate sites by stable IDs for both studies."""
    with (NEW / "sites.jsonl").open(encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            panel, n, data = json.loads(line)
            yield i, Site(panel, n, Example(*data))


def flags() -> dict[int, Screen]:
    """Read all four controls from the same book and prior-text screen."""
    out: dict[int, Screen] = {}
    with (NEW / "overlap.tsv").open(encoding="ascii") as f:
        for line in f:
            i, pg, previous, pg4, previous4 = map(int, line.split())
            if i in out:
                raise ValueError("Duplicate example identifier")
            out[i] = Screen(pg, previous, pg4, previous4)
    return out


def run() -> None:
    """Write the copy check and keep the source text in the ignored directory."""
    NEW.mkdir(parents=True, exist_ok=True)
    count: Counter[tuple[str, str]] = Counter()
    with (
        connect() as db,
        (NEW / "sites.jsonl").open("w", encoding="utf-8") as records,
        (NEW / "texts.tsv").open("w", encoding="utf-8") as check,
    ):
        for i, site in enumerate(build(db), 1):
            print(json.dumps(site, ensure_ascii=False), file=records)
            print(i, site.index, " ".join(site.example.tokens), sep="\t", file=check)
            count[(site.panel, site.example.kind)] += 1
    for key, n in sorted(count.items()):
        print(*key, n)


if __name__ == "__main__":
    run()
