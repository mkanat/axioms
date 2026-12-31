"""Recount the small experiment by physically listing supplied sequences."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.prose.combined.checks.report import numbers, rows
from ai.training.prose.combined.checks.run import Trial

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.combined.checks.report import Row, Seq

type Group = tuple[str, str, str]
type Key = tuple[str, str, str, str]
type Offers = tuple[Seq, Seq, Seq, Seq]
LENGTHS = (1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 13, 18, 33, 38)
LEFT = {
    32: "thirty_two_plus",
    12: "twelve_to_thirty_one",
    6: "six_to_eleven",
    3: "three_to_five",
    2: "two",
    1: "one",
    0: "alone",
}
COLUMNS = (
    "n",
    "pages",
    "changed",
    "before",
    "after",
    "gains",
    "losses",
    "up",
    "down",
    "net",
    "without_best",
    "without_ten",
)


def paragraphs(path: Path) -> Iterator[Seq]:
    """Partition the input at End using no row boundaries or precomputed matches."""
    data = numbers(path)
    if len(data) > 1_500_000:
        raise ValueError("Only use physical enumeration for the small run")
    start = 2
    for i in range(start, len(data)):
        if data[i] == 0:
            yield tuple(data[start:i])
            start = i + 1


def spans(row: Seq) -> Iterator[Seq]:
    """List every string needed to distinguish the exposure classes."""
    for size in LENGTHS:
        for end in range(size, len(row) + 1):
            yield row[end - size : end]


def training_matches(path: Path, requested: list[Seq]) -> set[Seq]:
    """Scan the pilot training text directly, retaining only relevant spans."""
    targets = {s for r in requested for s in spans(r)}
    return {s for r in paragraphs(path) for s in spans(r) if s in targets}


@dataclass(slots=True)
class Sources:
    """Store exactly the known passages in each source."""

    t: set[Seq]
    e: set[Seq] = field(default_factory=set)
    p: set[Seq] = field(default_factory=set)

    def start(self, *, initial: bool) -> None:
        """Close one paragraph or clear the article."""
        if initial:
            self.e.clear()
        else:
            self.e.update(self.p)
        self.p.clear()

    def add(self, r: Seq, end: int) -> None:
        """Make only the currently supplied word visible."""
        for size in LENGTHS:
            if size <= end:
                self.p.add(r[end - size : end])

    def sources(self, s: Seq) -> str:
        """Label any source combination."""
        return (
            "T" * (s in self.t) + "E" * (s in self.e) + "P" * (s in self.p)
        ) or "absent"

    def opening(self, r: Seq, p: int, k: int, *, only_training: bool) -> str:
        """Search exactly at each reporting threshold, from the longest first."""
        for size, label in LEFT.items():
            if size > p:
                continue
            seq = r[p - size : p + k]
            if seq in self.t or (
                not only_training and (seq in self.e or seq in self.p)
            ):
                return label
        return "absent"

    def assembly(self, s: Seq, *, only_training: bool) -> Iterator[Group]:
        """Compare all contiguous pieces and find a minimum cost path to position six."""
        scope = "T_" if only_training else "all_"
        cost = [8, 0, 8, 8, 8, 8, 8, 8]
        longest = crossed = missing = 0
        for end in range(2, 8):
            for start in range(end):
                part = s[start:end]
                if part not in self.t and (
                    only_training or (part not in self.e and part not in self.p)
                ):
                    missing += bool(start and end == start + 2)
                elif start:
                    cost[end] = min(cost[end], cost[start] + 1)
                    longest = max(longest, end - start)
                else:
                    crossed = end - 1
        yield "six", scope + "largest_piece", str(longest)
        yield "six", scope + "after_last", str(crossed)
        yield "six", scope + "pieces_needed", str(cost[-1] % 8)
        yield "six", scope + "internal_new_pairs", str(missing)

    def groups(self, r: Seq, p: int, k: int) -> Iterator[Group]:
        """Recompute exposure features, counting pairs from the last visible position."""
        name = "next" if k == 1 else "six"
        seq = r[p : p + k]
        provenance = self.sources(seq)
        yield name, "source", provenance
        yield name, "positions_on_left", self.opening(r, p, k, only_training=False)
        yield (
            name,
            "training_positions_on_left",
            self.opening(r, p, k, only_training=True),
        )
        pair = self.sources(r[p - 1 : p + 1])
        if k == 1:
            yield name, "pair", pair
            if pair == "absent":
                left = (r[p - 1],) not in self.t
                right = (r[p],) not in self.t
                yield (
                    name,
                    "unknown_in_new_pair",
                    ("neither", "left", "right", "both")[int(left) + 2 * int(right)],
                )
                if left:
                    repeat = (r[p - 1],) in self.e or r[p - 1] in r[: p - 1]
                    yield name, "left_unknown", "seen" if repeat else "first"
                if provenance == "absent":
                    yield name, "new", "unavailable"
        elif provenance == "absent":
            yield "six", "new_first_pair", str(int(pair == "absent"))
            for only in (False, True):
                yield from self.assembly(r[p - 1 : p + 6], only_training=only)


@dataclass(slots=True)
class Effects:
    """Rebuild paired effects, accumulating exact wins and losses per article."""

    n: int = 0
    old: int = 0
    new: int = 0
    different: int = 0
    gains: int = 0
    losses: int = 0
    effect: Counter[int] = field(default_factory=Counter)

    def add(self, page: int, reference: Seq, baseline: Seq, reply: Seq) -> None:
        """Compare two actual strings with the author."""
        before = baseline == reference
        after = reply == reference
        self.n += 1
        self.old += before
        self.new += after
        self.different += baseline != reply
        self.gains += after and not before
        self.losses += before and not after
        self.effect[page] += int(after) - int(before)

    def check(self, r: Row) -> None:
        """Compare every paired statistic with the mathematical definition."""
        v = list(self.effect.values())
        ordered = sorted((i for i in v if i > 0), reverse=True)
        delta = sum(v)
        counts = (
            self.n,
            len(v),
            self.different,
            self.old,
            self.new,
            self.gains,
            self.losses,
            len(ordered),
            sum(i < 0 for i in v),
            delta,
            delta - sum(ordered[:1]),
            delta - sum(ordered[:10]),
        )
        for name, value in zip(COLUMNS, counts, strict=True):
            if int(r[name]) != value:
                raise ValueError((r, name, value))


def record(
    data: dict[Key, Effects], identity: Group, page: int, author: Seq, answers: Offers
) -> None:
    """Keep all three comparisons on the same author positions."""
    for i, name in enumerate(("one", "strong", "history")):
        key = (*identity, name)
        if key not in data:
            data[key] = Effects()
        data[key].add(
            page, author, answers[i][: len(author)], answers[-1][: len(author)]
        )


def load(path: Path) -> dict[int, Seq]:
    """Restore all changes from One."""
    data = numbers(path)
    return {data[i]: tuple(data[i + 1 : i + 7]) for i in range(0, len(data), 7)}


class Answers:
    """Recreate fallback choices independently of the primary scorer."""

    def __init__(self, t: Trial, name: str, train: Seq) -> None:
        """Use published changes for all four policies, including the official combined ledger."""
        p = t.home / "prose"
        self.origins = numbers(p / "literal" / "dev.one")[
            3 if name == "six" else 5 :: 8
        ]
        strength = "short_" if t.pilot else "strong_"
        local = t.base / "prose" / "history"
        self.strong = load(p / "literal" / ("dev." + strength + name))
        self.article = load(
            (local / "pilot" if t.pilot else local)
            / ("dev.sixchange" if name == "six" else "dev.change")
        )
        self.combined = load(p / "combined" / ("dev." + name))
        self.text = train

    def at(self, n: int) -> Offers:
        """Read until a separator, or distinguish absence by negative IDs."""
        origin = self.origins[n]
        base = (-1,) * 6
        if origin:
            base = self.text[origin + 1 : origin + 7]
            if 0 in base:
                base = base[: base.index(0)]
            base += (0,) * (6 - len(base))
        return (
            base,
            self.strong.get(n, base),
            self.article.get(n, base),
            self.combined.get(n, base),
        )


def checkpoints(size: int) -> Iterator[tuple[str, int]]:
    """Enumerate all response tasks once per opening."""
    yield "next", 1
    yield "ordinary" if size else "terminal", 1
    yield "through", 6
    yield "short" if size < 6 else "six", 6
    if size >= 2:
        yield "two", 2
    if size >= 3:
        yield "three", 3


def compare(path: Path, data: dict[Key, Effects]) -> int:
    """Require exact agreement of requests, page coverage and paired outcomes."""
    size = len(data)
    for row in rows(path):
        key = row["trial"], row["scope"], row["group"], row["comparison"]
        if key in data:
            data.pop(key).check(row)
    if data:
        raise ValueError(f"Missing comparisons {list(data)[:2]}")
    return size


def verify(t: Trial) -> None:
    """Run independent direct checks on every pilot or synthetic opening."""
    text = t.home / "links" / "index" / "text"
    target = list(paragraphs(t.inputs / "text"))
    pages = numbers(t.inputs / "pages")
    seen = Sources(training_matches(text, target))
    train = tuple(numbers(text))
    totals: dict[Key, Effects] = {}
    exposure: dict[Key, Effects] = {}
    writers = {key: Answers(t, key, train) for key in ("next", "six")}
    n = 0
    for row, (r, page) in enumerate(zip(target, pages, strict=True)):
        seen.start(initial=not row or pages[row - 1] != page)
        for p in range(1, len(r) + 1):
            seen.add(r, p)
            actual = r[p : p + 6] + (0,) * 6
            for label, writer in writers.items():
                choices = writer.at(n)
                for task, length in checkpoints(len(r) - p):
                    record(totals, (label, "all", task), page, actual[:length], choices)
                k = 1 if label == "next" else 6
                if p + k <= len(r):
                    for group in seen.groups(r, p, k):
                        record(exposure, group, page, actual[:k], choices)
            n += 1
    a = compare(t.work / "scores.tsv", totals)
    b = compare(t.work / "exposure.tsv", exposure)
    message = (
        f"{n} openings, {a} total and {b} exposure groups, {len(seen.t)} supplied forms"
    )
    (t.work / "availability.log").write_text(message + "\n", encoding="ascii")
    print(message)


if __name__ == "__main__":
    verify(Trial("dev", pilot=True))
