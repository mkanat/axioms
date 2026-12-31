"""Balance independent, single-answer readings and keep the method key separate."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from hashlib import sha256
from itertools import islice
from math import ceil
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.free.reading.checks import CHECKS, Display, probes
from ai.training.prose.free.reading.design import key
from ai.training.prose.free.reading.material import (
    FIRST,
    LAST,
    LIMIT,
    SHORT,
    WIDTH,
    Vocabulary,
)
from ai.training.prose.prepare import page_rows

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.free.reading.design import Panel
    from ai.training.prose.free.sample import Opening

type Exposure = tuple[str, int, str, int]
WINDOWS = (SHORT, LIMIT)
SIZE = 64
LOAD = 20000


def identify(view: Display) -> str:
    """Use the identical bytes independently of author, method and horizon."""
    return sha256("\t".join(view).encode()).hexdigest()


class Packet(NamedTuple):
    """One reader receives exactly one shuffled list."""

    name: str
    views: list[Display]

    def text(self) -> str:
        """Do not include the key or any other article cues."""
        return "".join(
            f"{i}\t{c}\t{a}\t{e}\n" for i, (c, a, e) in enumerate(self.views, 1)
        )

    def digest(self) -> str:
        """Bind the eventual grades to these exact displays and their order."""
        return sha256(self.text().encode()).hexdigest()


@dataclass(slots=True)
class Batch:
    """Allocate at most one view per article and per displayed context."""

    i: int
    pages: set[int] = field(default_factory=set)
    contexts: set[str] = field(default_factory=set)
    views: list[Display] = field(default_factory=list)
    cost: int = 0

    def accepts(self, view: Display, pages: set[int], cost: int) -> bool:
        """Spread longer readings and prevent a second view of the same material."""
        return (
            len(self.views) < SIZE
            and self.cost + cost <= LOAD
            and self.pages.isdisjoint(pages)
            and view.context not in self.contexts
        )

    def add(self, view: Display, pages: set[int], cost: int) -> None:
        """Reserve this packet for this view and block related views."""
        self.pages.update(pages)
        self.contexts.add(view.context)
        self.views.append(view)
        self.cost += cost

    def finish(self, layer: int) -> Packet:
        """Conceal the identities of the checks in the randomized order."""
        name = f"p{layer * 10000 + self.i + 1:05}"
        combined = [*self.views, *(p.display for p in probes(name))]
        ordered = sorted(combined, key=lambda v: key("order", name, identify(v)))
        if len({v.context for v in ordered}) != len(ordered):
            raise ValueError("Context repeated in a reader packet")
        return Packet(name, ordered)


def arrange(pages: dict[Display, set[int]], layer: int) -> list[Packet]:
    """Reassign and reshuffle each entire reading independently."""
    contexts = Counter(v.context for v in pages)
    articles = Counter(p for group in pages.values() for p in group)
    loads = {v: v.cost() for v in pages}
    needed = max(
        *contexts.values(),
        *articles.values(),
        ceil(len(pages) / SIZE),
        ceil(sum(loads.values()) / LOAD),
    )
    batches = [Batch(i) for i in range(needed)]

    def pressure(v: Display) -> tuple[int, int, bytes]:
        """Place the most constrained groups first."""
        size = max(contexts[v.context], *(articles[p] for p in pages[v]))
        return -size, -(loads[v] // 32), key("queue", layer, identify(v))

    for v in sorted(pages, key=pressure):
        token, cost = identify(v), loads[v]
        available = [b for b in batches if b.accepts(v, pages[v], cost)]
        if available:
            dest = min(
                available,
                key=lambda b: (
                    len(b.views),
                    b.cost // 400,
                    key("batch", layer, token, b.i),
                ),
            )
        else:
            dest = Batch(len(batches))
            batches.append(dest)
        dest.add(v, pages[v], cost)
    result = [b.finish(layer) for b in batches if b.views]
    controls = {p.display for p in CHECKS}
    displays = Counter(v for batch in result for v in batch.views if v not in controls)
    if displays != Counter(pages.keys()):
        raise ValueError("Each display needs one reading in each layer")
    return result


class Book(NamedTuple):
    """Keep every use of the same text, including cross-panel reuses."""

    panels: list[Panel]
    views: dict[Exposure, Display]
    packets: list[Packet]

    def assignment(self) -> str:
        """Bind method names, articles, exposure and substitution flags to text."""
        entries = []
        for panel in self.panels:
            entries.append("\t".join(map(str, panel[:4])))
            for t in panel.cases:
                for name, f in t.forms.items():
                    for w in WINDOWS:
                        token = identify(self.views[(panel.name, t.q.n, name, w)])
                        entries.append(
                            "\t".join(
                                map(
                                    str,
                                    (
                                        panel.name,
                                        *t.q,
                                        t.clean,
                                        t.unique,
                                        t.donor,
                                        t.depth,
                                        name,
                                        w,
                                        f.answer.at(w).stop,
                                        token,
                                    ),
                                )
                            )
                        )
        return "\n".join(entries) + "\n"

    def digest(self) -> str:
        """Require identical method and reading assignments on replay."""
        return sha256(self.assignment().encode()).hexdigest()


def check_page(book: Book, panel: str, q: Opening, index: int, rows: list[str]) -> None:
    """Check both horizons of a single display directly against the source."""
    if not 0 <= index < len(rows):
        raise ValueError("Incorrect article")
    supplied = []
    for row in rows[:index]:
        supplied.extend(row.casefold().split())
        supplied.append("[¶]")
    words = rows[index].casefold().split()
    if q.cut > len(words):
        raise ValueError("Cut past paragraph")
    supplied.extend(words[: q.cut])
    if len(supplied) > WIDTH:
        supplied = [*supplied[:FIRST], "[omitted]", *supplied[-LAST:]]
    method = "XX" if panel == "cross" else "author"
    for w in WINDOWS:
        view = book.views[(panel, q.n, method, w)]
        if view.context != " ".join(supplied):
            raise ValueError(("Context mismatch", q))
        if method == "author":
            close = "end" if len(words) - q.cut < w else "open"
            if (
                view.candidate != " ".join(words[q.cut : q.cut + w])
                or view.close != close
            ):
                raise ValueError(("Author mismatch", q, w))


def verify_context(book: Book, folder: Path, split: str) -> None:
    """Reconstruct all unedited openings and author displays from the text lines."""
    selected: dict[int, list[tuple[str, Opening]]] = defaultdict(list)
    for p in book.panels:
        for t in p.cases:
            selected[t.q.page].append((p.name, t.q))
    start = 0
    with (
        (folder / f"{split}.pages").open(encoding="utf-8") as pages,
        (folder / f"{split}.txt").open(encoding="utf-8") as text,
    ):
        for page, _, count in page_rows(pages):
            rows = list(islice(text, count))
            for panel, q in selected.pop(page, []):
                check_page(book, panel, q, q.row - start, rows)
            start += count
    if selected:
        raise ValueError("Missing article")


def prepare(panels: list[Panel], base: Path, split: str) -> Book:
    """Construct the two blinded windows from the issued writing ledgers."""
    vocabulary = Vocabulary(base, split)
    views: dict[Exposure, Display] = {}
    pages: dict[Display, set[int]] = defaultdict(set)
    for panel in panels:
        for t in panel.cases:
            for name, (given, answer) in t.forms.items():
                context = vocabulary.show(given)
                for w in WINDOWS:
                    a = answer.at(w)
                    tag = "end" if a.stop == "End" else "open"
                    view = Display(context, vocabulary.show(a.words), tag)
                    pages[view].add(t.q.page)
                    views[(panel.name, t.q.n, name, w)] = view
    packets = [*arrange(pages, 0), *arrange(pages, 1)]
    book = Book(panels, views, packets)
    verify_context(book, base / "links", split)
    return book
