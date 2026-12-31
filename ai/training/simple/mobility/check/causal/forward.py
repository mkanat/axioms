"""Check deletions by starting at the text on the relevant rows."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.mobility.check.causal.paths import Lesson, Placement
from ai.training.simple.mobility.check.observe import (
    CLASSES,
    LITERAL,
    Index,
    learned,
    line,
    observe,
    unique,
)

if TYPE_CHECKING:
    from ai.training.simple.mobility.check.causal.paths import Exchange, Graph
    from ai.training.simple.mobility.check.causal.revoke import Change
    from ai.training.simple.mobility.check.observe import Pair, Teachers
    from ai.training.simple.mobility.check.replay import ReadRows

type Findings = dict[Exchange, set[Placement]]


def read(source: ReadRows, pages: set[int]) -> dict[int, Pair]:
    """Use original row numbers even when only a few pages are retained."""
    rows = {n: (line(a), line(b)) for n, (a, b) in enumerate(source()) if n in pages}
    if rows.keys() != pages:
        raise ValueError("Some supporting text is missing")
    return rows


def index(found: Findings, change: Change) -> Index:
    """Qualify teachers within a physically restricted subset of the rows."""
    links: Teachers = {}
    for (x, y), sites in found.items():
        if (
            (x, y) not in change.banned
            and len({s.page for s in sites}) >= 2
            and len({s.ordinary for s in sites}) >= 2
            and len({s.simple for s in sites}) >= 2
        ):
            links.setdefault(tuple(x.split()), {})[tuple(y.split())] = LITERAL
    return Index.build(links)


def proposals(
    text: Pair, page: int, depth: int, using: Index | None
) -> tuple[tuple[Exchange, Placement], ...]:
    """Induce every possible exchange on this page from the given teachers."""
    return tuple(
        ((x, y), Placement(n, p, q, a, b, d))
        for x, y, n, p, q, a, b, d, _ in observe(*text, page, depth, using)
    )


class Page(NamedTuple):
    """Remember only the literal proposals that every run will need."""

    number: int
    text: Pair
    literal: tuple[tuple[Exchange, Placement], ...]


class Reading:
    """Reconstruct the entire learner for a subset of source texts."""

    def __init__(self, text: dict[int, Pair], pages: frozenset[int]) -> None:
        """Start with literal observations across each pair of texts."""
        self.parts: dict[int, list[Page]] = {0: [], 1: [], 2: []}
        for p in sorted(pages):
            self.parts[p % 3].append(Page(p, text[p], proposals(text[p], p, 1, None)))

    def scan(self, parts: set[int], change: Change) -> Findings:
        """Learn recursively with a fresh pool of teachers for each row class."""
        found: Findings = {}
        for k in sorted(parts):
            origin = (
                index(self.scan(parts - {k}, change), change)
                if len(parts) > 1
                else None
            )
            for page in self.parts[k]:
                if page.number == change.page:
                    continue
                for pair, s in page.literal:
                    found.setdefault(pair, set()).add(s)
                if origin is None:
                    continue
                for pair, s in proposals(page.text, page.number, len(parts), origin):
                    found.setdefault(pair, set()).add(s)
        return found

    def placements(self, pair: Exchange, change: Change) -> tuple[Placement, ...]:
        """Return every resulting placement for a previously unseen pair."""
        return tuple(sorted(self.scan({0, 1, 2}, change).get(pair, ())))


def check_origins(graph: Graph, text: dict[int, Pair], known: Index) -> None:
    """Try every teacher in the full corpus at every relevant row.

    One index computed after all three rounds has the full set of one-class
    and two-class teachers. A site first available in the third round requires
    all three classes, so it can never supply one of these origin tables.
    """
    for node, sites in graph.items():
        phrase = (tuple(node.pair[0].split()), tuple(node.pair[1].split()))
        for site in sites:
            page = site.place.page
            a, b = text[page]
            if site.place.stage == 1:
                if (node.pair, site.place) not in proposals((a, b), page, 1, None):
                    raise ValueError(("Missing literal match", node, site))
                continue
            classes = node.classes ^ CLASSES[page % 3]
            locations = unique(a, b)
            found = set()
            for origin in known.matches(a, b, page):
                if origin.teachers & (1 << classes) and phrase in learned(
                    a, b, [origin], locations
                ):
                    found.add(
                        Lesson((" ".join(origin.left), " ".join(origin.right)), classes)
                    )
            if found != set(site.via):
                raise ValueError(("Different routes on full text", node, site, found))
