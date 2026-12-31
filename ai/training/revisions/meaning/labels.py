"""Read evaluation sources after the plain-text writer has finished."""

from __future__ import annotations

import argparse
from collections import defaultdict
from itertools import product
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.entries.lookup import connect
from ai.training.corpus.links.lookup import Paragraphs, References
from ai.training.revisions.meaning.positions import DATA

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.corpus.entries.markup.scan import Link

type Pair = tuple[int, int]
type Record = tuple[str, str, str, int, int]
LINKS = DATA.parents[1] / "links"


def key(x: int, y: int) -> Pair:
    """Merge both directions for a lexical label."""
    return min(x, y), max(x, y)


def direct() -> Iterator[Record]:
    """Read only unmarked relations, preserving lexical sense and direction."""
    with connect() as db:
        yield from db.execute(
            """
            SELECT e.head, r.target, r.kind, r.entry, r.sense
              FROM entries e JOIN relations r ON e.id = r.entry
              WHERE e.source='' AND r.source=''
                AND r.kind IN ('synonyms','antonyms')
                AND e.head<>r.target AND r.target<>''
            """
        )


class Dictionary:
    """One point for a synonym in some listed sense. Zero for a listed opposite."""

    def __init__(self, names: dict[str, int], records: Iterable[Record]) -> None:
        """Treat unmarked conflicts as unresolved, including wider entry claims."""
        self.senses: dict[Pair, set[Pair]] = defaultdict(set)
        self.values: dict[Pair, int] = {}
        self.marked: dict[Pair, set[tuple[int, int, int]]] = defaultdict(set)
        self.literal: set[Pair] = set()
        observed: dict[Pair, int] = {}
        self.conflicts: set[Pair] = set()
        for a, b, kind, entry, sense in records:
            x = names.get(a, 0)
            y = names.get(b, 0)
            if not x or not y or x == y:
                continue
            k = key(x, y)
            label = int(kind == "synonyms")
            if observed.setdefault(k, label) != label:
                self.conflicts.add(k)
            if sense >= 0:
                self.senses[(x, y)].add((entry, sense))
                self.values[k] = label
        for pair in self.conflicts:
            self.values.pop(pair, None)

    def markers(self, names: dict[str, int], records: Iterable[Link]) -> None:
        """Require the same directed label at a sense and literally in the source."""
        for row in records:
            x = names.get(row.head, 0)
            y = names.get(row.target, 0)
            if (x, y) not in self.senses or row.kind not in {"synonyms", "antonyms"}:
                continue
            if self.label(x, y) == int(row.kind == "synonyms"):
                self.literal.add(key(x, y))
                self.marked[(x, y)].add((row.page, row.revision, row.definition))

    def confirmed(self, x: int, y: int, z: int) -> bool:
        """Check both literal labels, allowing either sense direction."""
        return key(x, y) in self.literal and key(x, z) in self.literal

    def one_definition(self, x: int, y: int, z: int) -> bool:
        """Require the same outgoing source definition for both markers."""
        return bool(self.marked.get((x, y), set()) & self.marked.get((x, z), set()))

    def same_source(self, x: int, y: int, z: int) -> bool:
        """Require both directed relations attached to precisely the same sense."""
        return bool(self.senses.get((x, y), set()) & self.senses.get((x, z), set()))

    def label(self, x: int, y: int) -> int | None:
        """Keep absent and conflicting relationships outside the denominator."""
        return self.values.get(key(x, y))

    @property
    def counts(self) -> str:
        """Report coverage before restricting to any candidate list."""
        return f"dictionary {len(self.values)} synonyms {sum(self.values.values())} conflicts {len(self.conflicts)}"


class Display(NamedTuple):
    """A reference and up to three independent witness pages."""

    target: int
    pages: tuple[int, ...]


def separate(x: Display, y: Display) -> bool:
    """Require at least one page for each spelling with distinct IDs."""
    return x.pages != y.pages or len(x.pages) >= 2


class Destinations:
    """Accept a label only if no occurrence points elsewhere or is unresolved."""

    def __init__(self, records: Iterable[tuple[int, int, int, bool]]) -> None:
        """Discard duplicate paragraphs as witnesses while keeping their conflicts."""
        seen: dict[int, int] = {}
        pages: dict[int, set[int]] = defaultdict(set)
        bad: set[int] = set()
        for x, target, page, eligible in records:
            if not target or seen.setdefault(x, target) != target:
                bad.add(x)
            elif eligible and len(pages[x]) < 3:
                pages[x].add(page)
        self.targets = {
            x: Display(seen[x], tuple(sorted(group)))
            for x, group in pages.items()
            if x not in bad
        }

    def label(self, x: int, y: int) -> int | None:
        """Give credit to an exact matching destination, retaining disagreement."""
        a = self.targets.get(x)
        b = self.targets.get(y)
        if a is None or b is None or not separate(a, b):
            return None
        return int(a.target == b.target)

    def distinct_pages(self, x: int, y: int, z: int) -> bool:
        """Require three distinct pages witnessing the three spellings."""
        return any(
            len({a, b, c}) == 3
            for a, b, c in product(
                self.targets[x].pages, self.targets[y].pages, self.targets[z].pages
            )
        )

    def multiple(self, *ids: int) -> bool:
        """Require independent replication of every destination."""
        return all(len(self.targets[i].pages) > 1 for i in ids)


def repeated(split: str) -> set[int]:
    """Recover every case-folded repetition excluded by the shared link study."""
    with (LINKS / f"{split}.repeats.tsv").open(encoding="ascii") as f:
        return {int(line.partition("\t")[0]) for line in f}


def displays(names: dict[str, int], split: str) -> Iterator[tuple[int, int, int, bool]]:
    """Record literal complete displays. Unmatched titles constitute conflicts."""
    removed = repeated(split)
    lookup: dict[int, int] = {}
    with (
        Paragraphs(split) as text,
        References(split) as refs,
        (LINKS / f"{split}.ids").open(encoding="ascii") as ids,
    ):
        if len(text) != refs.rows:
            raise ValueError("Inconsistent evaluation rows")
        for i, page in zip(range(len(text)), ids, strict=True):
            links = refs.links(i)
            if not links:
                continue
            words = text.text(i).casefold().split()
            for link in links:
                if link.stop - link.start > 3:
                    continue
                if link.row != i or not 0 <= link.start < link.stop <= len(words):
                    raise ValueError("Bad display offsets")
                x = names.get(" ".join(words[link.start : link.stop]), 0)
                if not x:
                    continue
                k = link.target
                if k not in lookup:
                    target = refs.target(k)
                    if target.key != k:
                        raise ValueError("Wrong reference")
                    lookup[k] = target.page or 0
                yield x, lookup[k], int(page), i not in removed


def resolved(path: Path) -> Destinations:
    """Replay the independent destination table."""
    with path.open(encoding="ascii") as f:
        return Destinations(
            (int(x), int(y), int(p), ok == "1")
            for x, y, p, ok in (line.split() for line in f)
        )


def terms(folder: Path) -> dict[str, int]:
    """Translate by exact casefolded spelling, discarding the missing value."""
    with (folder / "centers").open(encoding="utf-8") as f:
        return {line.rstrip("\n"): i for i, line in enumerate(f) if i}


def export(split: str) -> None:
    """Create a checkable record of which centres had usable references."""
    ids = terms(DATA / "train")
    out = DATA / (split + ".displays")
    with out.open("w", encoding="ascii") as f:
        for x, y, p, ok in displays(ids, split):
            print(x, y, p, int(ok), file=f)
    print(split, len(resolved(out).targets), "unambiguous")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    export(parser.parse_args().split)
