"""Choose distinct source pages before dispatching any candidate for a reading."""

from __future__ import annotations

from collections import defaultdict
from hashlib import sha256
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.checks.reading.inputs import Proposal

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.descriptions.checks.reading.inputs import Article

PANELS = (
    ("ordinary", 320),
    ("changes", 192),
    ("novel", 128),
    ("meaning", 96),
    ("missing", 80),
)
PUBLISHER = "publisher"
SWAP = "swap"
type Key = tuple[str, ...]


def order(*parts: int | str) -> str:
    """Use separate reproducible orders for selection, assignment and display."""
    d = sha256(b"article description readings, 2026\n")
    for part in parts:
        d.update(str(part).encode())
        d.update(b"\0")
    return d.hexdigest()


def changes(a: Article, left: str, right: str) -> bool:
    """Require two displayed and completed whole answers differing after folding."""
    x, y = a.methods[left], a.methods[right]
    return x.complete() and y.complete() and x.text != y.text


def eligible(a: Article, panel: str) -> bool:
    """Choose on explicit strata. Availability of a foil never selects a page."""
    if panel == "missing":
        return bool(a.text) and a.status in {"null", "empty"} and not a.label
    if not a.text or not a.label:
        return False
    if panel == "ordinary":
        return True
    if panel == "changes":
        return changes(a, "donor", "repeated")
    if panel == "novel":
        return a.novel
    if panel == "meaning":
        return changes(a, "meaning", "meaning_raw")
    raise ValueError(f"Unknown panel {panel}")


class Selection(NamedTuple):
    """Fixed enrollment, including how many eligible pages remained."""

    panel: str
    quota: int
    eligible: int
    available: int
    enrolled: int


class Page(NamedTuple):
    """Every method is assessed on this one page, even on abstention."""

    panel: str
    article: Article
    donor: int
    options: dict[str, Proposal]
    tags: tuple[str, ...] = ()


class Used:
    """Exclude duplicate entities and duplicate displayed context."""

    def __init__(self) -> None:
        """Start a fresh sample or donor list."""
        self.ids: set[str] = set()
        self.prose: set[str] = set()

    def has(self, a: Article) -> bool:
        """Reject if either key has been displayed."""
        return a.key() in self.ids or a.text.casefold() in self.prose

    def add(self, a: Article) -> None:
        """Mark both keys as used."""
        self.ids.add(a.key())
        self.prose.add(a.text.casefold())


def draw(
    split: str,
    rows: Sequence[Article],
    panels: Sequence[tuple[str, int]] = PANELS,
) -> tuple[list[Page], list[Selection], Used]:
    """Never backfill a panel with another kind of question."""
    used = Used()
    pages: list[Page] = []
    pools: list[Selection] = []
    for group, quota in panels:
        source = [r for r in rows if eligible(r, group)]
        pool = [r for r in source if not used.has(r)]
        pool.sort(key=lambda a: order("select", group, split, a.page))
        n = 0
        for a in pool:
            if n == quota:
                break
            if used.has(a):
                continue
            options = a.methods.copy()
            if a.label:
                options[PUBLISHER] = Proposal("end", a.label)
            pages.append(Page(group, a, -1, options))
            used.add(a)
            n += 1
        pools.append(Selection(group, quota, len(source), len(pool), n))
    return pages, pools, used


def masks(label: str) -> Iterator[tuple[Key, str]]:
    """Expose all alphabetic slots in a two-or-more position label."""
    words = tuple(label.split())
    if len(words) >= 2:
        for i, word in enumerate(words):
            if word.isalpha():
                yield (*words[:i], "", *words[i + 1 :]), word


def donors(
    rows: Sequence[Article], pages: Sequence[Page], used: Used
) -> dict[Key, list[tuple[Article, str]]]:
    """Index matching supplied labels of other pages by all but one Mass."""
    keys = {key for p in pages for key, _ in masks(p.article.label)}
    bucket: dict[Key, list[tuple[Article, str]]] = defaultdict(list)
    for r in rows:
        if not r.label or not r.text or used.has(r):
            continue
        for key, word in masks(r.label):
            if key in keys:
                bucket[key].append((r, word))
    return bucket


def exchange(
    split: str, rows: Sequence[Article], pages: Sequence[Page], used: Used
) -> list[Page]:
    """Where possible offer a label differing only at a prose-supported position."""
    bucket = donors(rows, pages, used)
    result = []
    for item in pages:
        a = item.article
        visible = set(a.text.casefold().split())
        choices = (
            r
            for key, original in masks(a.label)
            if original in visible
            for r, change in bucket[key]
            if change not in visible and not used.has(r)
        )
        donor = min(
            choices,
            key=lambda r: order("swap", split, a.page, r.page),
            default=None,
        )
        if donor is None:
            result.append(item)
            continue
        used.add(donor)
        options = {**item.options, SWAP: Proposal("end", donor.label)}
        result.append(Page(item.panel, a, donor.page, options))
    return result
