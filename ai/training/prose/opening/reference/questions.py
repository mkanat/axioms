"""Draw repeated-use questions without sharing label or answer files with writers."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import groupby
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.corpus.links.lookup import References
from ai.training.prose.opening.ledger import Text, numbers
from ai.training.prose.opening.reference.events import WORK

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable, Iterator, Sequence
    from typing import TextIO

    from ai.training.corpus.links.lookup import Link

LIMIT = 100_000


class Use(NamedTuple):
    """The zero-based paragraph and position of a Mass."""

    row: int
    at: int


class Three(NamedTuple):
    """First observations in three distinct paragraphs in source order."""

    a: Use
    b: Use
    c: Use

    def save(self, f: TextIO) -> None:
        """Disclose only these six addresses."""
        print(*self.a, *self.b, *self.c, file=f)


class Verified(NamedTuple):
    """A link with a single verified page, usable only to ask or score a question."""

    use: Use
    link: Link
    page: int


class Prompt(NamedTuple):
    """An inference question and a physically separate answer key."""

    locations: Three
    truth: int
    widths: tuple[int, int, int]
    shared: bool


def rare(flags: bytes, counts: Sequence[int]) -> bytes:
    """Apply the original spelling threshold to X, including unknown spellings."""
    return bytes(
        flag and (i + 1 >= len(counts) or counts[i + 1] - counts[i] < LIMIT)
        for i, flag in enumerate(flags)
    )


def unlabelled(
    rows: Iterable[int], get: Callable[[int], Sequence[int]], keep: bytes
) -> Iterator[Three]:
    """Issue the question as soon as X appears in a third paragraph."""
    seen: dict[int, list[Use]] = defaultdict(list)
    for r in rows:
        for pos, x in enumerate(get(r)):
            if not keep[x]:
                continue
            uses = seen[x]
            if len(uses) == 3 or (uses and uses[-1].row == r):
                continue
            uses.append(Use(r, pos))
            if len(uses) == 3:
                yield Three._make(uses)


def linked(
    rows: Iterable[int],
    get: Callable[[int], Sequence[int]],
    keep: bytes,
    refs: References,
) -> Iterator[Prompt]:
    """Select verified uses but conceal the bounds, titles and answers."""
    seen: dict[int, list[Verified]] = defaultdict(list)
    for r in rows:
        for s in refs.links(r):
            dest = refs.target(s.target)
            if dest.status != "exact" or dest.page is None:
                continue
            row = get(r)
            for pos, x in enumerate(row[s.start : s.stop], s.start):
                if not keep[x]:
                    continue
                uses = seen[x]
                if len(uses) == 3 or (uses and uses[-1].use.row == r):
                    continue
                uses.append(Verified(Use(r, pos), s, dest.page))
                if len(uses) != 3:
                    continue
                a, b, c = uses
                if a.page == b.page or c.page not in {a.page, b.page}:
                    continue
                yield question(get, a, b, c)


def question(
    get: Callable[[int], Sequence[int]], a: Verified, b: Verified, c: Verified
) -> Prompt:
    """Record whether the final folded display repeats either preceding one."""

    def display(t: Verified) -> Sequence[int]:
        return get(t.use.row)[t.link.start : t.link.stop]

    return Prompt(
        Three(a.use, b.use, c.use),
        int(b.page == c.page),
        (
            a.link.stop - a.link.start,
            b.link.stop - b.link.start,
            c.link.stop - c.link.start,
        ),
        display(c) == display(a) or display(c) == display(b),
    )


def draw(split: str) -> None:
    """Scan the article once without labels, then separately draw the editorial probe."""
    folder = ROOT / "prose" / split
    pages = numbers(folder / "pages")
    text = Text(folder)
    work = WORK / split
    work.mkdir(parents=True, exist_ok=True)
    counts = numbers(ROOT / "links" / "index" / "counts")
    keep = rare((folder / "letters").read_bytes(), counts)
    summary: Counter[str] = Counter()
    with (work / "plain").open("w", encoding="ascii") as out:
        for _, rows in groupby(range(len(pages)), key=pages.__getitem__):
            active = False
            for q in unlabelled(rows, text.row, keep):
                q.save(out)
                summary["plain"] += 1
                active = True
            summary["plain_articles"] += active
    with (
        References(split) as refs,
        (work / "linked").open("w", encoding="ascii") as out,
        (work / "labels").open("w", encoding="ascii") as labels,
    ):
        for _, rows in groupby(range(len(pages)), key=pages.__getitem__):
            active = False
            for p in linked(rows, text.row, keep, refs):
                p.locations.save(out)
                print(p.truth, *p.widths, int(p.shared), file=labels)
                summary["linked"] += 1
                active = True
            summary["linked_articles"] += active
    with (work / "selection").open("w", encoding="ascii") as out:
        for name, n in sorted(summary.items()):
            print(name, n, file=out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    draw(parser.parse_args().split)
