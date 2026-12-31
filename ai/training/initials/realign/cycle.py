"""Test both stable assignments implied by the observed alternating sequence."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.initials.controls import marked
from ai.training.initials.realign.assess import digits, reverse, trials
from ai.training.initials.realign.grid import Grid, load
from ai.training.initials.realign.learn import HALVES, add_votes, prepare
from ai.training.initials.realign.panel import reviewed
from ai.training.initials.realign.paths import TRAIN, WORK, markers, paths
from ai.training.initials.realign.writing import opening, winners
from ai.training.initials.scan import examples
from ai.training.initials.write import Lookup

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.initials.realign.grid import Rows
    from ai.training.initials.realign.learn import Item
    from ai.training.initials.realign.paths import Paths


FIXED = ("A7B8", "A8B7")
type Grids = list[Grid]


def observe(table: Grid, key: str, options: Paths) -> tuple[str, list[int]]:
    """Inspect the same longest suffix used by the reading rule."""
    for i in range(len(key) + 1):
        source = table.columns.get(key[i:])
        if source:
            counts = [source[m] for m in options]
            if any(counts):
                return key[i:] or "<empty>", counts
    return "<none>", [0] * len(options)


def columns(fixed: dict[str, Rows], items: list[Item], choices: bytes) -> Grids:
    """Rebuild the two sources, retaining each side's own original signs."""
    data = [fixed[h].copy() for h in HALVES]
    for row, i in zip(items, choices, strict=True):
        data[row.fold // 2][(row.own, row.options[i])] += 1
    return [Grid(d) for d in data]


def update(tables: Grids, items: list[Item]) -> bytes:
    """Apply the same two response functions to every ambiguous row."""
    return bytes(
        e.options.index(tables[1 - e.fold // 2].decide(e.other, e.options))
        for e in items
    )


def changed(
    items: list[Item], x: bytes, y: bytes
) -> Iterator[tuple[int, Item, str, str]]:
    """Locate differing decisions by abbreviation without using them for a vote."""
    n = 0
    with TRAIN.open(encoding="utf-8") as stream:
        for line in stream:
            group, page, _, _, _, s, masks = line.rstrip("\n").split("\t")
            if " " not in masks:
                continue
            i = n
            n += 1
            if x[i] == y[i]:
                continue
            row = items[i]
            if row.fold != int(group) or row.options != tuple(masks.split()):
                raise ValueError("Training order changed")
            yield i, row, page, s
    if n != len(items):
        raise ValueError("Wrong number of items")


def differences(items: list[Item], x: bytes, y: bytes) -> int:
    """Summarize the movement, selecting a representative from the leading spelling."""
    shifted = 0
    positions = 0
    pages = set()
    short: Counter[str] = Counter()
    readings: dict[str, Counter[tuple[str, str, Paths]]] = defaultdict(Counter)
    first = {}
    for i, row, page, s in changed(items, x, y):
        a, b = row.options[x[i]], row.options[y[i]]
        shifted += len(a) != len(b)
        positions += (int(a, 2) ^ int(b, 2)).bit_count()
        pages.add(page)
        short[s] += 1
        pattern = (row.own, row.other, row.options)
        readings[s][pattern] += 1
        first.setdefault((s, pattern), i)
    s = short.most_common(1)[0][0]
    winner = readings[s].most_common(1)[0][0]
    print(
        "total",
        len(items),
        "different rows",
        short.total(),
        "starts",
        shifted,
        "word memberships",
        positions,
    )
    print(
        "pages", len(pages), "short spellings", len(short), "top", short.most_common(6)
    )
    print("trace", s, "positions", winner, "frequency", readings[s][winner])
    return first[(s, winner)]


def verify(
    tables: Grids, items: list[Item], index: int, label: str, expected: bytes
) -> None:
    """Check the entire response and show the two sets of votes on one example."""
    got = update(tables, items)
    if got != expected:
        raise ValueError("Not the stated response")
    print(label, len(got), "responses verified")
    example = items[index]
    own = example.fold // 2
    for i, table in enumerate(tables):
        key = example.own if i == own else example.other
        suffix, counts = observe(table, key, example.options)
        print(
            "source",
            HALVES[i],
            "suffix",
            suffix,
            "votes",
            counts,
            "choice",
            table.decide(key, example.options),
        )


def rebuild() -> None:
    """Cross the two phases and verify both fixed points and the actual cycle."""
    items, fixed = prepare()
    states = [(WORK / f"{w}.indices").read_bytes() for w in ("previous", "later")]
    index = differences(items, *states)
    seed = [Grid(fixed[h]) for h in HALVES]
    verify(seed, items, index, "unique", (WORK / "cross.indices").read_bytes())
    for i, n in enumerate(("7 to 8", "8 to 7")):
        verify(columns(fixed, items, states[i]), items, index, n, states[1 - i])
    for i, tag in enumerate(FIXED):
        mixed = bytes(states[(item.fold // 2) ^ i][j] for j, item in enumerate(items))
        verify(columns(fixed, items, mixed), items, index, tag, mixed)
        add_votes(items, mixed, fixed, tag)


def inspect() -> None:
    """Compare the two fixed points against the same previously seen references."""
    profiles = [Grid(load(tag)) for tag in FIXED]
    omitted = markers()["0123"]
    labels = reverse("test")
    views = reviewed()
    total: Counter[str] = Counter()
    for key, t in trials("test").items():
        shape = marked(t.e.prior, omitted)
        candidates = paths(t.e.prior, t.e.answer())
        a, b = (digits(table.decide(shape, candidates)) for table in profiles)
        total["queries"] += 1
        total["different"] += a != b
        total["starts"] += a[0] != b[0]
        if key in labels:
            total["reverse"] += 1
            total["reverse_changed"] += a[0] != b[0]
            total["reverse_A7B8"] += a[0] == labels[key]
            total["reverse_A8B7"] += b[0] == labels[key]
        if key not in views:
            continue
        left, right = views[key]
        if left.letters == right.letters and left.letters.isdigit():
            total["letters"] += 1
            total["letters_changed"] += a != b
            total["letters_A7B8"] += a == left.letters
            total["letters_A8B7"] += b == left.letters
    print("reading", sorted(total.items()))


def continuations() -> None:
    """Restore the fixed-mark writer using the two new assignment tables only."""
    tables = {tag: winners(load("write-" + tag)) for tag in FIXED}
    lookup = Lookup.prepare(e.prior for e in examples("test"))
    with (WORK / "test.fixed").open("w", encoding="utf-8") as f:
        for e in examples("test"):
            out = opening(e.prior, lookup, tables)
            f.write("\t".join((str(e.row), str(e.column), *out)) + "\n")


if __name__ == "__main__":
    rebuild()
    inspect()
    continuations()
