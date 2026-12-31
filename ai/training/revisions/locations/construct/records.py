"""Reconstruct the scored text from source addresses after writing."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.links.lookup import Paragraphs
from ai.training.corpus.revisions.prepare import DEST
from ai.training.corpus.revisions.verify import DATES, period
from ai.training.revisions.locations.construct import prepare, write

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.revisions.locations.construct.paths import Text
    from ai.training.revisions.locations.construct.write import Action, Forecast


class Address(NamedTuple):
    """Numbers on the private side of each writer record."""

    page: int
    revision: int
    old: int
    new: int
    hidden: tuple[int, ...]


class Entry(NamedTuple):
    """The contractor's local IDs, completed reference and every hidden run."""

    address: Address
    when: str
    x: Text
    y: Text
    full: Text
    gaps: Action
    answer: Forecast


def identify(
    earlier: list[str], later: list[str], hidden: tuple[int, ...]
) -> tuple[Text, Text, Text, Action]:
    """Extend the earlier and visible numbering to omitted spellings for scoring."""
    positions = set(hidden)
    if tuple(sorted(positions)) != hidden or (
        positions and (min(positions) < 0 or max(positions) >= len(later))
    ):
        raise ValueError("Incorrect hidden coordinates")
    visible = [word for i, word in enumerate(later) if i not in positions]
    ids = {
        word: i for i, word in enumerate(dict.fromkeys(earlier + visible + later), 1)
    }
    x = tuple(map(ids.__getitem__, earlier))
    y = tuple(map(ids.__getitem__, visible))
    full = tuple(map(ids.__getitem__, later))
    runs: dict[int, list[int]] = defaultdict(list)
    for k, p in enumerate(hidden):
        runs[p - k].append(full[p])
    action = tuple((j, tuple(row)) for j, row in runs.items())
    if write.construct(y, action) != full:
        raise ValueError("Incomplete reference expansion")
    return x, y, full, action


def dates(split: str) -> dict[tuple[int, int], str]:
    """Read dates only after decisions have been issued."""
    table = {}
    with (DEST / f"{split}.dates.tsv").open(encoding="ascii") as source:
        for line in source:
            page, rev, day = line.split()
            table[(int(page), int(rev))] = DATES[period(day)]
    return table


class Pages:
    """Hold just one earlier article at a time, even for the all-paragraph study."""

    def __init__(self, split: str, later: Paragraphs, case: str) -> None:
        """Open the earlier and later source directories independently."""
        self.earlier = Articles(split)
        self.later = later
        self.calendar = dates(split)
        self.firsts = case != "article"
        self.page = -1
        self.start = self.old = self.end = -1
        self.text: list[str] = []
        self.case = case

    def original(self, ref: Address) -> tuple[list[str], list[str]]:
        """Check initial position and membership before comparing any forecast."""
        if ref.page != self.page:
            source = self.earlier.by_id(ref.page)
            now = self.later.by_row(ref.new)
            if (ref.page, ref.revision) != now[:2]:
                raise ValueError("Different revisions")
            self.page, self.start, self.end = now.page, now.first, now.stop
            self.old = source.first
            self.text = self.earlier.paragraphs(source)
        if self.firsts and (ref.new != self.start or ref.old != self.old):
            raise ValueError("Not initial paragraphs")
        if not self.start <= ref.new < self.end or (
            ref.old != -1 and not self.old <= ref.old < self.old + len(self.text)
        ):
            raise ValueError("Bad paragraph address")
        x = [] if ref.old == -1 else self.text[ref.old - self.old].split()
        y = self.later.text(ref.new).split()
        masked = prepare.remove(self.case, self.page, ref.new - self.start, tuple(y))
        if masked != set(ref.hidden):
            raise ValueError("Hidden position differs from design")
        return x, y

    def item(self, key: str, prompt: str, result: str) -> Entry:
        """Decode one record only after checking every writer input integer."""
        p, rev, i, j, *hidden = map(int, key.split())
        address = Address(p, rev, i, j, tuple(hidden))
        earlier, later = self.original(address)
        x, y, full, gaps = identify(earlier, later, address.hidden)
        if (x, y) != write.inputs(prompt):
            raise ValueError("Writer input differs from public observations")
        return Entry(
            address, self.calendar[(p, rev)], x, y, full, gaps, write.read(result)
        )


def records(split: str, case: str) -> Iterator[Entry]:
    """Require exactly one response per earlier-visible input and private key."""
    part = "dev" if split == "pilot" else split
    root = prepare.base(split, case)
    with (
        Paragraphs(part) as source,
        (root / "key").open(encoding="ascii") as keys,
        (root / "requests").open(encoding="ascii") as prompts,
        (root / "answers").open(encoding="ascii") as output,
    ):
        pages = Pages(part, source, case)
        for code, query, answer in zip(keys, prompts, output, strict=True):
            yield pages.item(code, query, answer)
