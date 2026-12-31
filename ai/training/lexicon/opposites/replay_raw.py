"""Recompute the complete event streams directly from case-preserving text files."""

from __future__ import annotations

from collections import defaultdict
from itertools import islice
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.tables import PG
from ai.training.completion.index import ROOT
from ai.training.corpus.articles.index import shards
from ai.training.lexicon.opposites.continue_pairs import patterns
from ai.training.lexicon.opposites.exclude import EVENT, vocabulary
from ai.training.lexicon.opposites.screen import OUT, excluded_books

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

type Observation = tuple[int, int, int, int, int, int]
type Groups = dict[
    str, list[tuple[tuple[str, ...], int, list[tuple[tuple[str, ...], int]]]]
]


class Reader(NamedTuple):
    """Keep the opening spellings and signs in text form until the final comparison."""

    vocab: dict[str, int]
    starts: dict[str, int]
    parts: Groups

    @classmethod
    def load(cls) -> Reader:
        """Avoid every prepared numeric text stream or mapping during replay."""
        with (PG / "index/words").open() as f:
            ids = {s.removesuffix("\n"): i for i, s in enumerate(f)}
        names = list(ids)
        starts = {x: w.code for x, w in vocabulary().items()}
        parts: Groups = defaultdict(list)
        forms = patterns()
        for g in sorted({r.gap for r in forms}):
            group = sorted(
                (p for p in forms if p.gap == g), key=lambda p: -len(p.before)
            )
            gap = tuple(names[i] for i in group[0].after)
            left = [(tuple(names[i] for i in p.before), p.q // 2) for p in group]
            parts[gap[0]].append((gap, g // 2, left))
        return cls(ids, starts, parts)

    def emit(self, row: list[str], doc: int, pos: int) -> Iterator[Observation]:
        """Find X by looking left from the start of M and keep each exact alignment."""
        for i, word in enumerate(row):
            if not i or word not in self.parts:
                continue
            x = self.starts.get(row[i - 1])
            if x is None:
                continue
            for gap, g, earlier in self.parts[word]:
                end = i + len(gap)
                if tuple(row[i:end]) != gap:
                    continue
                marker = 0
                for u, m in earlier:
                    if i > len(u) and tuple(row[i - 1 - len(u) : i - 1]) == u:
                        marker = m
                        break
                y = self.vocab.get(row[end], 2**32 - 1) if end < len(row) else 0
                yield doc, pos + i - 1, x, g, marker, y


def expected(name: str) -> Iterator[Observation]:
    """Stream the saved six fields of every training and external occurrence."""
    with (OUT / f"{name}.events").open("rb") as f:
        while buf := f.read(EVENT.size * 65536):
            yield from EVENT.iter_unpack(buf)


def original(
    name: str, source: Iterable[tuple[str, str]], reader: Reader
) -> Iterator[Observation]:
    """Count coordinates and article, book or speech boundaries directly from rows."""
    skip = excluded_books() if name == "pg" else set()
    pos = 2
    doc = -1
    previous = ""
    for line, identity in source:
        if identity != previous or name == "turns":
            doc += 1
            previous = identity
        row = line.casefold().split()
        if not skip or identity.strip() not in skip:
            yield from reader.emit(row, doc, pos)
        pos += len(row) + 1


def audit(name: str, source: Iterable[tuple[str, str]], reader: Reader) -> str:
    """Check even cases without the earlier origin, including End and unseen answers."""
    n = active = boundary = unknown = 0
    for x, y in zip(original(name, source, reader), expected(name), strict=True):
        if x != y:
            raise ValueError(f"Event {n} in {name}: {x} versus {y}")
        n += 1
        active += x[4] != 0
        boundary += x[-1] == 0
        unknown += x[-1] == 2**32 - 1
    return f"{name} {n} {active} {boundary} {unknown}"


def run() -> None:
    """Read each raw text file once and check article boundaries independently."""
    reader = Reader.load()
    with (OUT / "raw.txt").open("w") as report:
        print("source uses marked end unknown", file=report)
        for source, part in (("speech", "turns"), ("pg19", "pg"), ("articles", "")):
            root = ROOT / source
            with (root / "train.txt").open() as f, (root / "train.ids").open() as ids:
                feed = zip(f, ids, strict=True)
                if part:
                    print(audit(part, feed, reader), file=report, flush=True)
                    continue
                for block in shards():
                    name = "page" + block.name
                    print(
                        audit(name, islice(feed, block.stop - block.first), reader),
                        file=report,
                        flush=True,
                    )
                if next(feed, None) is not None:
                    raise ValueError("More articles than index parts")


if __name__ == "__main__":
    run()
