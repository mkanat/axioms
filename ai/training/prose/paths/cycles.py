"""Join equal states of stationary writers and certify infinite continuations."""

from __future__ import annotations

import csv
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.paths.sample import MISSING, Step, claims, numbers, visible

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.paths.sample import Words

type Edges = dict[Words, tuple[int, Words]]


class Fate(NamedTuple):
    """Distances count real Masses before a decision or the start of a cycle."""

    outcome: str
    distance: int
    period: int = 0
    cycle: Words = ()


def follow(start: Words, edges: Edges, known: dict[Words, Fate]) -> Fate:
    """Stop at a certified result, a repeated state, or an unobserved decision."""
    order: dict[Words, int] = {}
    state = start
    while state not in known and state not in order:
        if state not in edges:
            known[state] = Fate("unresolved", 0)
            break
        mass, successor = edges[state]
        if mass in {0, MISSING}:
            known[state] = Fate("end" if not mass else "silent", 0)
            break
        order[state] = len(order)
        state = successor
    trail = list(order)
    if state in order:
        loop = trail[order[state] :]
        fate = Fate("cycle", 0, len(loop), min(loop))
        for item in loop:
            known[item] = fate
        trail = trail[: order[state]]
    fate = known[state]
    for item in reversed(trail):
        fate = fate._replace(distance=fate.distance + 1)
        known[item] = fate
    return known[start]


def place(edges: Edges, state: Words, trace: tuple[Step, ...]) -> None:
    """Collect transitions while checking that identical states always agree."""
    for mass, _, _, width in trace:
        if width > len(state) + 1:
            raise ValueError("Earlier words needed for a Three decision")
        successor = (*state, mass)[-width:] if width else ()
        edge = mass, successor
        if edges.setdefault(state, edge) != edge:
            raise ValueError("Conflicting choices at the same ending")
        if mass in {0, MISSING}:
            break
        state = successor


class Opening(NamedTuple):
    """A measured starting state, including its page and overlap flag."""

    i: int
    state: Words
    article: int
    clear: bool
    position: int
    remaining: int


class Matched(NamedTuple):
    """How much of the author's continuation is known exactly."""

    real: int
    terminal: int

    def result(self, length: int) -> int:
        """Use minus one for a decision missing before a mismatch."""
        if not length:
            return self.terminal
        if length <= self.real:
            return 1
        return -1 if self.terminal < 0 else 0


def match(item: Opening, edges: Edges, text: memoryview[int]) -> Matched:
    """Compare only along the path established by the emitted decisions."""
    state = item.state
    real = 0
    while state in edges:
        word, state = edges[state]
        if word != text[item.position + real + 1]:
            return Matched(real, 0)
        if not word:
            return Matched(real, 1)
        real += 1
    return Matched(real, -1)


def survival(path: Path, openings: list[Opening], runs: list[list[Matched]]) -> None:
    """Tally exact prefixes and paired changes with explicit censoring."""
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(
            [
                "clear",
                "h",
                "n",
                "three",
                "joint",
                "unknown_three",
                "unknown_joint",
                "wins",
                "losses",
            ]
        )
        for clear in (0, 1):
            for h in (1, 6, 12, 24, 36, 60, 0):
                counts = Counter(
                    (a.result(h), b.result(h))
                    for item, a, b in zip(openings, runs[0], runs[1], strict=True)
                    if (not clear or item.clear) and h <= item.remaining
                )
                writer.writerow(
                    (
                        clear,
                        h or "end",
                        counts.total(),
                        sum(n for (a, _), n in counts.items() if a == 1),
                        sum(n for (_, b), n in counts.items() if b == 1),
                        sum(n for (a, _), n in counts.items() if a == -1),
                        sum(n for (_, b), n in counts.items() if b == -1),
                        counts[(0, 1)],
                        counts[(1, 0)],
                    )
                )


def expand(path: Path, mode: int, edges: Edges) -> int:
    """Add the later votes in breadth-first order, one vote per new state."""
    data = memoryview(path.read_bytes()).cast("I")
    start = len(edges)
    last = 6
    p = 0
    while p < len(data):
        k, depth, size, mass, held, width = data[p : p + 6]
        state = tuple(data[p + 6 : p + 6 + size])
        p += 6 + size
        if k != mode:
            continue
        if state in edges or len(state) != size or not last <= depth < 64:
            raise ValueError("Invalid expansion order")
        if held > size or (k == 0 and held != size):
            raise ValueError("Invalid retained width")
        if mass not in {0, MISSING} and k and width != held + 1:
            raise ValueError("Joint extension lost its evidence")
        place(edges, state, (Step(mass, held, 0, width),))
        last = depth
    added = len(edges) - start
    if added > 100000:
        raise ValueError("Too many extra decisions")
    if (
        added < 100000
        and last < 63
        and any(m not in {0, MISSING} and nxt not in edges for m, nxt in edges.values())
    ):
        raise ValueError("Unexplained stop in state expansion")
    return added


def analyze(base: Path, split: str, out: Path) -> None:
    """Certify cycles before and after the additional votes."""
    starts, text, pages = (
        numbers(base / "prose" / split / name) for name in ("starts", "text", "pages")
    )
    screen = numbers(base / "prose" / "overlap" / f"{split}.rows")
    runs: list[list[Matched]] = []
    starts_seen: list[Opening] = []
    with (out / "cycles.tsv").open("w", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(
            [
                "method",
                "extra",
                "clear",
                "outcome",
                "period",
                "n",
                "within_six",
                "within_64",
                "articles",
                "states",
                "cycles",
                "largest",
                "max_distance",
                "first",
            ]
        )
        for k, name in enumerate(("three_1", "joint_1")):
            edges: Edges = {}
            starts_seen = []
            row = 0
            for claim in claims(out / "claims"):
                row, p = visible(starts, claim, row)
                state = tuple(text[p + 1 - claim.w3 : p + 1])
                place(edges, state, claim.trace[k])
                clear = not any(screen[2 * row : 2 * row + 2])
                starts_seen.append(
                    Opening(
                        claim.i, state, pages[row], clear, p, starts[row + 1] - p - 2
                    )
                )
            for expanded in (False, True):
                added = expand(out / "extra", k, edges) if expanded else 0
                if expanded and not added:
                    continue
                for clear_only in (0, 1):
                    for result in counts(starts_seen, edges, clear=bool(clear_only)):
                        writer.writerow((name, added, clear_only, *result))
            runs.append([match(item, edges, text) for item in starts_seen])
    survival(out / "long.tsv", starts_seen, runs)


def counts(
    openings: list[Opening], edges: Edges, *, clear: bool
) -> list[tuple[str, str, *tuple[int, ...]]]:
    """Count sampled starts, distinct digraph cycles and direct observations."""
    known: dict[Words, Fate] = {}
    groups: dict[tuple[str, str], list[Opening]] = defaultdict(list)
    for item in openings:
        if clear and not item.clear:
            continue
        f = follow(item.state, edges, known)
        groups[(f.outcome, "all")].append(item)
        if f.period:
            groups[(f.outcome, str(f.period))].append(item)
    result: list[tuple[str, str, *tuple[int, ...]]] = []
    for key, items in sorted(groups.items()):
        values = [known[item.state] for item in items]
        cycles = Counter(f.cycle for f in values if f.period)
        required = [
            f.distance + (f.period or 1) for f in values if f.outcome != "unresolved"
        ]
        result.append(
            (
                *key,
                len(items),
                sum(n <= 6 for n in required),
                sum(n <= 64 for n in required),
                len({x.article for x in items}),
                len({x.state for x in items}),
                len(cycles),
                max(cycles.values(), default=0),
                max(f.distance for f in values),
                items[0].i,
            )
        )
    return result
