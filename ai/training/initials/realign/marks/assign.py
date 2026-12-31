"""Recount omissions after revising the positions that supply initials."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.initials.collect import compress, sign
from ai.training.initials.controls import marked
from ai.training.initials.inventory import omissions
from ai.training.initials.realign.grid import base, load
from ai.training.initials.realign.learn import inputs
from ai.training.initials.realign.paths import WORK, Uses, markers

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.initials.collect import Words
    from ai.training.initials.realign.grid import Rows


HERE = WORK / "marks"
METHODS = ("near", "keep", "cross")
type Marks = dict[str, set[str]]


class Record(NamedTuple):
    """Pair a visible word sequence with three alternative sets of positions."""

    prior: Words
    selected: tuple[str, ...]


def assignments() -> Iterator[Record]:
    """Permit each aligned row exactly once per reading."""
    skip = markers()["0123"]
    choices = iter((WORK / "cross.indices").read_bytes())
    for item in inputs():
        order = item.options
        first = order[0]
        if len(order) == 1:
            masks = (first, first, first)
        else:
            masks = (first, base(item.prior, order, skip)["keep"], order[next(choices)])
        if any(compress(item.prior, m) != item.short for m in set(masks)):
            raise ValueError("Invalid projection")
        yield Record(item.prior, masks)
    if next(choices, None) is not None:
        raise ValueError("More than one projected choice per ambiguous row")


def record(keys: Marks, counts: dict[str, Uses]) -> None:
    """List the sources of changed signs and the evidence for each spelling."""
    if keys["near"] != omissions():
        raise ValueError("The original omissions differ")
    with (
        (HERE / "signs.tsv").open("w", encoding="utf-8") as signs,
        (HERE / "changes.tsv").open("w", encoding="utf-8") as changes,
    ):
        for w in sorted(set.union(*keys.values())):
            value = sum(1 << i for i, k in enumerate(METHODS) if w in keys[k])
            signs.write(f"{w}\t{value}\n")
            if value != 7:
                cells = [f"{c.taken[w]}\t{c.omitted[w]}" for c in counts.values()]
                changes.write("\t".join((w, sign(w), str(value), *cells)) + "\n")
    for k, words in keys.items():
        visible = {w for w in words if sign(w) != "."}
        print(
            k,
            len(words),
            "visible",
            len(visible),
            "capital",
            sum(sign(w) == "U" for w in visible),
            "new",
            len(visible - keys["near"]),
            "lost",
            len({w for w in keys["near"] - visible if sign(w) != "."}),
        )


def labels() -> Marks:
    """Apply the same threshold to the three resulting sets of interior positions."""
    counts = {k: Uses() for k in METHODS}
    changed: Counter[str] = Counter()
    with (HERE / "rows.tsv").open("w", encoding="utf-8") as file:
        for prior, choices in assignments():
            for method, mask in zip(METHODS, choices, strict=True):
                counts[method].add(prior, mask)
                changed[method] += mask != choices[0]
            changed["any"] += len(set(choices)) > 1
            changed["keep-cross"] += choices[1] != choices[2]
            file.write("\t".join((" ".join(prior), *choices)) + "\n")
    print("assignment differences", changed)
    keys = {k: c.markers() for k, c in counts.items()}
    record(keys, counts)
    return keys


def recover() -> Marks:
    """Read the observed omission sets in a stable order."""
    keys = {k: set[str]() for k in METHODS}
    with (HERE / "signs.tsv").open(encoding="utf-8") as file:
        for line in file:
            w, bits = line.split()
            for i, k in enumerate(METHODS):
                if int(bits) & (1 << i):
                    keys[k].add(w)
    return keys


def counts(keys: Marks) -> None:
    """Cross the three sets of assigned positions with the three sets of signs."""
    columns: dict[tuple[str, str], Rows] = {
        (a, b): Counter() for a in METHODS for b in METHODS
    }
    changed: Counter[str] = Counter()
    with (HERE / "rows.tsv").open(encoding="utf-8") as f:
        for line in f:
            p, *masks = line.split("\t")
            masks[-1] = masks[-1].rstrip("\n")
            prior = tuple(p.split())
            original = marked(prior, keys["near"])
            for b, skip in keys.items():
                key = original if b == "near" else marked(prior, skip)
                changed[b] += key != original
                for a, mask in zip(METHODS, masks, strict=True):
                    columns[(a, b)][(key, mask)] += 1
    print("changed signs on alignable training rows", changed)
    for (a, b), cells in columns.items():
        if b == "near" and cells != load("write-" + a):
            raise ValueError("Mismatch with original positional columns")
        if cells.total() != 1481975:
            raise ValueError("Invalid training denominator")
        with (HERE / f"{a}-{b}.cells").open("w", encoding="utf-8") as f:
            for (key, mask), n in sorted(cells.items()):
                f.write(f"{key}\t{mask}\t{n}\n")


if __name__ == "__main__":
    HERE.mkdir(parents=True, exist_ok=True)
    learned = labels()
    if recover() != learned:
        raise ValueError("Signs changed on disk")
    counts(learned)
