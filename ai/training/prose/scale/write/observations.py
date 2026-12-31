"""Read author positions and sealed votes at the same request on every ladder."""

from __future__ import annotations

from itertools import chain
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import mapped
from ai.training.prose.free.metrics import Result
from ai.training.prose.free.sample import read
from ai.training.prose.scale.shared import TAGS, sample
from ai.training.prose.scale.write.choices import DIRECT, FREE, LITERAL
from ai.training.prose.scale.write.counts import Match
from ai.training.prose.scale.write.ledger import (
    decisions,
    parents,
    placements,
    root,
)

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.free.sample import Opening
    from ai.training.prose.scale.write.ledger import (
        Position,
    )

PANEL = {"main": "", "dense": "dense", "free": "free"}
METHODS = tuple(w.name for w in FREE)
RULES = ("text", "text_col")


class Query(NamedTuple):
    """One opening, answer and fixed diagnostics computed for every size."""

    o: Opening
    goal: Result
    scopes: tuple[str, ...]
    panel: str

    @property
    def long(self) -> bool:
        """Distinguish the separate free trial."""
        return self.panel == "free"

    @property
    def metrics(self) -> tuple[str, ...]:
        """Collect paired questions only where enough author text is available."""
        k = len(self.goal.words)
        pairs = ("next", "through6")
        if k >= 6:
            pairs += ("six",)
        if self.long:
            pairs += ("through", "repeat", "period")
            pairs += tuple(str(j) for j in (12, 24, 36) if k >= j)
        return pairs


class Author:
    """Open the withheld text and full-index overlap flags after all issuance."""

    def __init__(self, base: Path, split: str) -> None:
        """Use the shared row, page, spelling and token boundaries."""
        path = base / "prose" / split
        self.starts = memoryview(mapped(path / "starts")).cast("I")
        self.words = memoryview(mapped(path / "text")).cast("I")
        self.pages = memoryview(mapped(path / "pages")).cast("I")
        self.overlap = memoryview(
            mapped(path.parent / "overlap" / f"{split}.rows")
        ).cast("I")
        self.alpha = (path / "letters").read_bytes()

    def annotate(self, o: Opening, panel: str) -> Query:
        """Do not look beyond the writer's own limit, even for End."""
        i = o.row
        start = self.starts[i] + o.cut
        stop = self.starts[i + 1] - 1
        if start > stop or self.pages[i] != o.page or o.cut < 1 or o.n != start - i - 3:
            raise ValueError(o)
        limit = 36 if panel == "free" else 6
        words = tuple(self.words[start : min(start + limit, stop)])
        goal = Result(words, "limit" if len(words) == limit else "End")
        kind = "first" if not i or self.pages[i - 1] != o.page else "later"
        length = "1-5" if o.cut <= 5 else "6-23" if o.cut <= 23 else "24+"
        scopes = ("all", kind, length)
        if not any(self.overlap[2 * i : 2 * i + 2]):
            scopes += ("clear",)
            if len(words) >= 6 and all(self.alpha[x] for x in words[:6]):
                scopes += ("clear_letters",)
        return Query(o, goal, scopes, panel)


class Ballot(NamedTuple):
    """All decisions at a single opening in a single corpus."""

    results: dict[str, Match]
    pos: Position
    forced: dict[str, dict[str, Match]]
    sources: dict[str, str]


def routes(folder: Path, tag: str) -> Iterator[tuple[int, str]]:
    """Read the branch of Text that actually supplied each choice."""
    with (folder / f"{tag}.steps.tsv").open(encoding="ascii") as f:
        for line in f:
            n, offset, via, *_ = line.split("\t")
            if offset != "0":
                raise ValueError("Multiple decisions for a direct vote")
            yield int(n), via


def take(
    streams: dict[str, Iterator[tuple[int, Result]]], q: Query
) -> dict[str, Match]:
    """Reject misordered streams or a short file."""
    out = {}
    for k, s in streams.items():
        n, d = next(s)
        if n != q.o.n:
            raise ValueError((k, n, q.o.n))
        out[k] = Match(q.goal, d)
    return out


class Source:
    """One draw. Read streams together without using vote sizes to select rows."""

    def __init__(self, path: Path, panel: str) -> None:
        """Use the fixed opening list for each supplied draw."""
        folder = path / PANEL[panel]
        self.questions = read(folder / "openings.tsv")
        long = panel == "free"
        self.pos = placements(path if long else folder)
        self.methods = {
            name: decisions(folder, name, limit=36 if long else 6)
            for name in (METHODS if long else DIRECT)
        }
        self.forced = (
            {}
            if long
            else {
                key: {name: decisions(folder / f"from-{key}", name) for name in LITERAL}
                for key in parents(path.name)
            }
        )
        self.routes = {} if long else {k: routes(folder, k) for k in RULES}

    def one(self, q: Query) -> Ballot:
        """Verify that the free trial is a subset of the main one."""
        if next(self.questions) != q.o:
            raise ValueError("Prompts disagree")
        p = next(self.pos)
        while q.long and p.n < q.o.n:
            p = next(self.pos)
        if p.n != q.o.n or p.width > q.o.cut or p.missing_prefix > q.o.cut:
            raise ValueError((p, q.o))
        via = {}
        for key, s in self.routes.items():
            n, v = next(s)
            if n != p.n:
                raise ValueError(("Wrong decision source", n))
            via[key] = v
        return Ballot(
            take(self.methods, q),
            p,
            {k: take(s, q) for k, s in self.forced.items()},
            via,
        )

    def finish(self, *, long: bool) -> None:
        """Require exact coverage of the selected requests."""
        if next(self.questions, None) is not None or (
            not long and next(self.pos, None) is not None
        ):
            raise ValueError("Surplus questions or positions")
        streams = chain(
            self.methods.values(),
            self.routes.values(),
            *(leg.values() for leg in self.forced.values()),
        )
        if any(next(it, None) is not None for it in streams):
            raise ValueError("Unexpected responses")
        self.pos.close()


def rows(
    base: Path, split: str, panel: str
) -> Iterator[tuple[Query, dict[str, Ballot]]]:
    """Supply a single comparison unit including all eleven answers per method."""
    out = root(base, split)
    sources = {tag: Source(out / tag, panel) for tag in TAGS}
    author = Author(base, split)
    page = -1
    for o in read(sample(base, split, PANEL[panel])):
        if o.page < page or (o.page == page and panel != "dense"):
            raise ValueError("Repeated or unordered source article")
        page = o.page
        q = author.annotate(o, panel)
        yield q, {k: r.one(q) for k, r in sources.items()}
    for r in sources.values():
        r.finish(long=panel == "free")
