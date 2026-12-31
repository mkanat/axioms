"""Save the support on both sides of each comparison before loading any labels."""

from __future__ import annotations

import argparse
import subprocess
from array import array
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import mapped
from ai.training.revisions.meaning.positions import DATA, DISTINCT, build

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path


class Arc(NamedTuple):
    """One directly observed exchange, with x smaller than y by spelling ID."""

    x: int
    y: int
    flags: int
    pages: int
    changes: int
    forward: int
    backward: int
    single: int
    stable: int
    shifted: int
    outer: int
    inner: int
    separated: int
    lower: int
    caps: int
    first: int
    second: int


class Pathway(NamedTuple):
    """An exchange absent from Arc, reachable via declared intermediaries."""

    x: int
    y: int
    flags: int
    count: int
    best: int
    chain: int
    reverse: int
    before: int
    after: int
    strict_arms: int
    mutual: int
    via: int


class Usage(NamedTuple):
    """Evidence from ordinary positions after removing shared pages."""

    common: int
    signed: int
    plain: int
    both: int
    far: int
    reflected: int
    flipped: int
    left: int
    right: int


type Numbers = tuple[int, ...]
type Links = Arc | Pathway
DIRECT = (
    "pages",
    "changes",
    "variety",
    "inner",
    "forward",
    "backward",
    "weaker",
    "both_orders",
    "separate",
    "single",
    "fixed",
    "shifted",
    "lower",
    "caps",
)
INDIRECT = (
    "third",
    "strongest",
    "chain",
    "reverse",
    "merge",
    "split",
    "strict_arms",
    "mutual",
)
CONTROLS = (
    "frequency",
    "signed",
    "plain",
    "neighbors",
    "outer",
    "reflected",
    "flipped",
)
SIZES = {"arcs": Struct("<17I"), "pathways": Struct("<12I")}
POSITIONS = Struct("<9I")
NA = 2**32 - 1


def methods(role: str) -> tuple[str, ...]:
    """Retain one fixed order for forecasts and checks."""
    return (DIRECT if role == "arcs" else INDIRECT) + CONTROLS


def structure(role: str) -> Struct:
    """Each row carries both spellings, context-independent flags and all scores."""
    return Struct(f"<{len(methods(role)) + 3}I")


def direct(a: Arc, *, reverse: bool) -> Numbers:
    """Two orders count only when different pages can supply them."""
    p = a.pages
    w = min(a.forward, a.backward, p // 2)
    return (
        p,
        a.changes,
        min(p, a.outer),
        min(p, a.inner),
        a.backward if reverse else a.forward,
        a.forward if reverse else a.backward,
        w,
        p if w else 0,
        p * a.separated,
        a.single,
        a.stable,
        a.shifted,
        a.lower,
        a.caps,
    )


def indirect(a: Pathway, *, reverse: bool) -> Numbers:
    """Keep shared earlier and later spellings unchanged in the opposite direction."""
    return (
        a.count,
        a.best,
        a.reverse if reverse else a.chain,
        a.chain if reverse else a.reverse,
        a.before,
        a.after,
        a.strict_arms,
        a.mutual,
    )


def controls(b: Usage, pages: int) -> Numbers:
    """Only the prevalence control can use the marginal number of pages."""
    return pages, b.signed, b.plain, b.both, b.far, b.reflected, b.flipped


def matrix(folder: Path, role: str) -> Iterator[tuple[Links, Usage]]:
    """Match each pair to its recorded ordinary positions."""
    size = SIZES[role]
    with (
        (folder / role).open("rb") as data,
        (folder / (role + ".positions")).open("rb") as labels,
    ):
        while block := data.read(size.size * 32768):
            frm = labels.read(POSITIONS.size * 32768)
            for row, usage in zip(
                size.iter_unpack(block), POSITIONS.iter_unpack(frm), strict=True
            ):
                yield Arc(*row) if role == "arcs" else Pathway(*row), Usage(*usage)
        if labels.read(1):
            raise ValueError("Too many ordinary comparisons")


class Inventory:
    """An adjacency list of paired observations. Every link is accessible both ways."""

    def __init__(self, folder: Path, role: str) -> None:
        """Construct a compact inverted list while keeping all earlier file order."""
        self.role = role
        self.kind = Arc if role == "arcs" else Pathway
        self.size = SIZES[role]
        self.data = mapped(folder / role)
        self.positions = mapped(folder / (role + ".positions"))
        self.counts = memoryview(mapped(folder / "ranges")).cast("I")[1::2]
        n, rest = divmod(len(self.data), self.size.size)
        if not n or rest or len(self.positions) != n * POSITIONS.size:
            raise ValueError("Inconsistent observations")
        self.first: array[int] = array("I", [NA]) * (len(self.counts) - 1)
        self.steps: array[int] = array("I", [NA]) * (2 * n)
        for i, row in enumerate(self.size.iter_unpack(self.data)):
            x, y = int(row[0]), int(row[1])
            if not 0 < x < y < len(self.first):
                raise ValueError("Wrong term number")
            self.steps[2 * i], self.steps[2 * i + 1] = self.first[x], self.first[y]
            self.first[x], self.first[y] = 2 * i, 2 * i + 1

    def candidates(self, x: int) -> Iterator[tuple[int, int, Numbers]]:
        """Yield every eligible partner for x, with all evidence in the same direction."""
        k = self.first[x]
        while k != NA:
            i, flip = divmod(k, 2)
            a = self.kind(*self.size.unpack_from(self.data, i * self.size.size))
            b = Usage(*POSITIONS.unpack_from(self.positions, i * POSITIONS.size))
            y = a.x if flip else a.y
            scores = (
                direct(a, reverse=bool(flip))
                if isinstance(a, Arc)
                else indirect(a, reverse=bool(flip))
            )
            yield y, a.flags, scores + controls(b, self.counts[y])
            k = self.steps[k]


class Winners:
    """Each method can abstain independently at ties or zero evidence."""

    def __init__(self, n: int) -> None:
        """Zero never denotes a term."""
        self.total = 0
        self.top = [0] * n
        self.winners = [0] * n

    def add(self, y: int, scores: Numbers) -> None:
        """Compare integer counts without a trained threshold or weighting."""
        self.total += 1
        for i, v in enumerate(scores):
            if v > self.top[i]:
                self.top[i] = v
                self.winners[i] = y
            elif v == self.top[i]:
                self.winners[i] = 0


def choices(folder: Path, role: str) -> None:
    """Record all support counts and the unique positive leaders."""
    source = Inventory(folder, role)
    record = structure(role)
    n = len(methods(role))
    with (
        (folder / (role + ".scores")).open("wb") as scores,
        (folder / (role + ".choices")).open("wb") as chosen,
    ):
        for x, start in enumerate(source.first):
            if start == NA:
                continue
            full, apart = Winners(n), Winners(n)
            for y, flags, values in source.candidates(x):
                scores.write(record.pack(x, y, flags, *values))
                full.add(y, values)
                if flags & DISTINCT:
                    apart.add(y, values)
            for subset, leaders in enumerate((full, apart)):
                if leaders.total:
                    chosen.write(
                        record.pack(x, subset, leaders.total, *leaders.winners)
                    )


def ballots(
    folder: Path, role: str, suffix: str
) -> Iterator[tuple[int, int, int, Numbers]]:
    """Replay raw supports or unique positive claims without running any writer."""
    fmt = structure(role)
    with (folder / f"{role}.{suffix}").open("rb") as data:
        while block := data.read(fmt.size * 32768):
            for row in fmt.iter_unpack(block):
                yield row[0], row[1], row[2], row[3:]


def run(folder: Path, name: str) -> None:
    """Keep alignment, ordinary usage comparisons and ranking separate."""
    if name == "choose":
        for role in SIZES:
            choices(folder, role)
    else:
        result = subprocess.check_output([build(name, folder), folder], text=True)
        (folder / (name + ".txt")).write_text(result, encoding="utf-8")
        print(result, end="")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("count", "compare", "choose"))
    parser.add_argument("split", choices=("train", "dev"))
    a = parser.parse_args()
    run(DATA / a.split, a.step)
