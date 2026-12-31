"""Choose recurring movements in English without specifying the moving words."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.discover_movements.mine import DATA, OUT, Order, read

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.discover_movements.mine import Aligned, Pattern

MODES = ("keep", "replace", "inverse", "insert", "delete", "extra")
ANY = "\0"


class Movement(NamedTuple):
    """A relation between whole rows, possibly leaving a Mass unspecified."""

    rule: Order

    def accepts(self, r: Order) -> bool:
        """Check geometry and the known sides of a change."""
        s = self.rule
        return (
            r.before == s.before
            and r.after == s.after
            and (s.remove in {ANY, r.remove})
            and (s.add in {ANY, r.add})
        )


def most[K](counts: Counter[K]) -> K:
    """Choose the most witnesses with a fixed order on ties."""
    n = max(counts.values())
    return min((k for k in counts if counts[k] == n), key=repr)


def selection(examples: Iterable[Aligned]) -> dict[str, Movement]:
    """Pick the leading actual movement in each task, retaining both directions."""
    replace: Counter[Order] = Counter()
    keep: Counter[Order] = Counter()
    insert: Counter[tuple[Pattern, Pattern]] = Counter()
    added: Counter[Order] = Counter()
    for s in examples:
        r = s.canonical().order
        if r.remove and r.add:
            replace[r] += 1
        elif r.remove or r.add:
            add = r.inverse() if r.remove else r
            insert[(add.before, add.after)] += 1
            added[add] += 1
        else:
            keep[r] += 1
    top = most(replace)
    alt = Order(*most(insert), "", ANY)
    return {
        "keep": Movement(most(keep)),
        "replace": Movement(top),
        "inverse": Movement(top.inverse()),
        "insert": Movement(alt),
        "delete": Movement(alt.inverse()),
        "extra": Movement(most(added).inverse()),
    }


def observations(
    rows: Iterable[Aligned], modes: dict[str, Movement]
) -> Iterator[tuple[str, Aligned]]:
    """Use each direction fitting the task, keeping the utterance boundaries."""
    for x in rows:
        for item in (x, x.inverse()):
            for label, move in modes.items():
                if move.accepts(item.order):
                    yield label, item


def observe() -> tuple[dict[str, Movement], dict[str, list[Aligned]]]:
    """Record the complete observations from training only."""
    rows = [x for _, _, x in read(DATA / "train.txt", OUT / "train.tsv")]
    modes = selection(rows)
    table: dict[str, list[Aligned]] = {k: [] for k in modes}
    for k, item in observations(rows, modes):
        table[k].append(item)
    return modes, table
