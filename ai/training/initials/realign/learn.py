"""Recount letter positions with the ambiguous training rows included once each."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.initials.controls import marked
from ai.training.initials.inventory import omissions
from ai.training.initials.realign.grid import Grid, base, save
from ai.training.initials.realign.paths import TRAIN, WORK, markers

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.initials.collect import Words
    from ai.training.initials.realign.grid import Rows
    from ai.training.initials.realign.paths import Paths

LIMIT = 12
HALVES = ("01", "23")


class Item(NamedTuple):
    """Precompute the signs available to each source before its first vote."""

    fold: int
    options: Paths
    both: str
    parent: str
    own: str
    other: str
    first: str


class Input(NamedTuple):
    """An observed short form and its possible projections."""

    group: str
    prior: Words
    short: str
    options: Paths


def inputs() -> Iterator[Input]:
    """Pass no locations or identifiers to the alignment rule."""
    with TRAIN.open(encoding="utf-8") as stream:
        for line in stream:
            group, _, _, _, p, short, masks = line.split("\t")
            yield Input(group, tuple(p.split()), short, tuple(masks.split()))


def prepare() -> tuple[list[Item], dict[str, Rows]]:
    """Store unambiguous cells, separating the two halves and four sequential parts."""
    mark = markers()
    parent = omissions()
    fixed: dict[str, Rows] = defaultdict(Counter)
    exposure: set[tuple[str, str, str]] = set()
    ambiguous = []
    for src in inputs():
        half = int(src.group) // 2
        key = marked(src.prior, mark["0123"])
        original = marked(src.prior, parent)
        own = marked(src.prior, mark[HALVES[half]])
        a = marked(src.prior, mark["0"])
        if len(src.options) > 1:
            other = marked(src.prior, mark[HALVES[1 - half]])
            ambiguous.append(
                Item(int(src.group), src.options, key, original, own, other, a)
            )
            for method, choice in base(src.prior, src.options, mark["0123"]).items():
                fixed[method][(key, choice)] += 1
                fixed["write-" + method][(original, choice)] += 1
            continue
        choice = src.options[0]
        fixed["single"][(key, choice)] += 1
        fixed["write-single"][(original, choice)] += 1
        fixed["case"][(marked(src.prior, set()), choice)] += 1
        fixed[HALVES[half]][(own, choice)] += 1
        fixed["part" + src.group][(a, choice)] += 1
        if (key, choice, src.short) not in exposure:
            exposure.add((key, choice, src.short))
            fixed["spellings"][(key, choice)] += 1
    return ambiguous, fixed


def add_votes(
    ambiguous: list[Item], indices: bytes, fixed: dict[str, Rows], name: str
) -> None:
    """Allow each ambiguous row a single vote in each of the two revisited tables."""
    counts = fixed["single"].copy()
    written = fixed["write-single"].copy()
    for row, i in zip(ambiguous, indices, strict=True):
        choice = row.options[i]
        counts[(row.both, choice)] += 1
        written[(row.parent, choice)] += 1
    if counts.total() != written.total():
        raise ValueError("Lost a training row")
    save(name, counts)
    save("write-" + name, written)
    (WORK / (name + ".indices")).write_bytes(indices)


def classify(ambiguous: list[Item], fixed: dict[str, Rows]) -> None:
    """Compare directions and two-source reassignments using fixed marking decisions."""
    single = Grid(fixed["single"])
    pooled = bytes(
        item.options.index(single.decide(item.both, item.options)) for item in ambiguous
    )
    print("once", len(pooled), sum(bool(i) for i in pooled), "not nearest", flush=True)
    add_votes(ambiguous, pooled, fixed, "once")
    halves = [fixed[name] for name in HALVES]
    current = bytes(len(pooled))
    state: list[bytes] = []
    for turn in range(1, LIMIT + 1):
        columns = [Grid(data) for data in halves]
        halves = [fixed[name].copy() for name in HALVES]
        orders = bytearray()
        for item in ambiguous:
            side = item.fold // 2
            choice = columns[1 - side].decide(item.other, item.options)
            halves[side][(item.own, choice)] += 1
            orders.append(item.options.index(choice))
        current = bytes(orders)
        before = state[-1] if state else bytes(len(current))
        changed = sum(i != j for i, j in zip(before, current, strict=True))
        print(
            "pass",
            turn,
            "changed",
            changed,
            "not nearest",
            sum(bool(i) for i in current),
            flush=True,
        )
        if turn == 1:
            add_votes(ambiguous, current, fixed, "cross")
        if current in state:
            print(
                "repeats",
                state.index(current) + 1,
                "period",
                len(state) - state.index(current),
                flush=True,
            )
            break
        state.append(current)
    add_votes(ambiguous, current, fixed, "later")
    add_votes(ambiguous, state[-1], fixed, "previous")


def chain(ambiguous: list[Item], fixed: dict[str, Rows]) -> None:
    """Predict successively disjoint articles with and without earlier predictions."""
    history: Rows = Counter()
    direct: Rows = Counter()
    previous = fixed["part0"].copy()
    for n in range(1, 4):
        simple = Grid(previous)
        feedback = Grid(previous + history)
        count = 0
        changed = 0
        for item in ambiguous:
            if item.fold != n:
                continue
            count += 1
            prior = simple.decide(item.first, item.options)
            updated = feedback.decide(item.first, item.options)
            changed += prior != updated
            direct[(item.first, prior)] += 1
            history[(item.first, updated)] += 1
            fixed["write-fresh"][(item.parent, prior)] += 1
            fixed["write-forward"][(item.parent, updated)] += 1
        print("next part", n, "ambiguous", count, "reassigned", changed, flush=True)
        previous.update(fixed["part" + str(n)])
    save("fresh", previous + direct)
    save("forward", previous + history)
    for name in ("fresh", "forward"):
        save("write-" + name, fixed["write-single"] + fixed["write-" + name])


def run() -> None:
    """Derive static and provisional alignments entirely within training articles."""
    ambiguous, fixed = prepare()
    for name in ("single", "case", "spellings", "write-single", *HALVES):
        save(name, fixed[name])
        print(name, len(fixed[name]), fixed[name].total(), flush=True)
    for name in ("near", "far", "keep", "caps", "both", "of"):
        save("use-" + name, fixed["single"] + fixed[name])
        save("write-" + name, fixed["write-single"] + fixed["write-" + name])
    classify(ambiguous, fixed)
    chain(ambiguous, fixed)


if __name__ == "__main__":
    run()
