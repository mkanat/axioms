"""Count unique first places gained and lost through each second-round link."""

from __future__ import annotations

import argparse
import subprocess
from collections import Counter
from dataclasses import dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.discover.bridges import read
from ai.training.editions.discover.chain import CHECK, TEST, TRAIN, Case
from ai.training.editions.discover.common import PRIMARY, compile_study, source
from ai.training.editions.discover.measure import cards
from ai.training.editions.discover.measure import read as ranks
from ai.training.editions.discover.trace import importance

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.editions.discover.bridges import Pairs
    from ai.training.editions.discover.common import Pair, Words
    from ai.training.editions.discover.measure import Card


class Position(NamedTuple):
    """A first place counts only when unique."""

    ahead: int
    equal: int

    def hit(self) -> int:
        """Score an unambiguously correct answer."""
        return int((self.ahead, self.equal) == (0, 1))


class Event(NamedTuple):
    """One new link and a candidate query containing its first word."""

    query: int
    pair: Pair
    first: Position
    single: Position
    almost: Position
    again: Position

    def effects(self) -> tuple[int, int]:
        """Include the chosen link either first among the additions or last."""
        return (
            self.single.hit() - self.first.hit(),
            self.again.hit() - self.almost.hit(),
        )

    def changed(self) -> bool:
        """Detect unique gains and losses in either direction."""
        return any(self.effects())


@dataclass
class Audit:
    """Keep sorted lists and independent rank results to validate all observations."""

    refs: list[Card]
    x: list[Words]
    y: list[Words]
    edge: Pairs
    again: Pairs

    def events(self) -> Iterator[Event]:
        """Verify every baseline rank and require a complete set of affected queries."""
        base = ranks(TEST / "edge.ranks", self.refs)
        later = ranks(TEST / "again.ranks", self.refs)
        new = dict(self.again - self.edge)
        if len(new) != len(self.again - self.edge):
            raise ValueError("Expected one additional partner per source")
        expected = {
            (i, x, new[x]) for i, r in enumerate(self.x) for x in set(r) & new.keys()
        }
        with (CHECK / "per-link.tsv").open(encoding="utf-8") as f:
            for line in f:
                i, x, y, *r = line.split()
                k = int(i)
                expected.remove((k, x, y))
                if len(r) != 8:
                    raise ValueError("Malformed rank data")
                a, b, c, d = (
                    Position(int(p), int(q))
                    for p, q in zip(r[::2], r[1::2], strict=True)
                )
                if a != (base[k].ahead, base[k].equal) or d != (
                    later[k].ahead,
                    later[k].equal,
                ):
                    raise ValueError("Baseline changed during replay")
                yield Event(k, (x, y), a, b, c, d)
        if expected:
            raise ValueError("Missing observation")

    def replay(self, changed: list[Event]) -> None:
        """Independently rescore every candidate for every unique-hit transition."""
        weights = importance(*source(TRAIN, PRIMARY))
        count = 0
        for e in changed:
            i = e.query
            case = Case(self.x[i], self.y, self.refs[i].right, weights)
            only, last = e.effects()
            if only and case.rank(self.edge | {e.pair}) != e.single:
                raise ValueError("Inconsistent single addition")
            if last and case.rank(self.again - {e.pair}) != e.almost:
                raise ValueError("Inconsistent single removal")
            count += abs(only) + abs(last)
        print(
            "Verified", count, "changes on", len(self.y), "candidates each", flush=True
        )


def tables(audit: Audit, *, replay: bool) -> None:
    """Write all link counts, plus each query where unique recovery changes."""
    counts: Counter[tuple[Pair, int, int]] = Counter()
    changed = []
    for e in audit.events():
        for index, effect in enumerate(e.effects()):
            counts[(e.pair, index, effect)] += 1
        if e.changed():
            changed.append(e)
    with (CHECK / "links.tsv").open("w", encoding="utf-8") as f:
        print(
            "x y offered only_gain only_loss last_gain last_loss".replace(" ", "\t"),
            file=f,
        )
        for pair in sorted(audit.again - audit.edge):
            n = sum(counts[(pair, 0, delta)] for delta in (-1, 0, 1))
            print(
                *pair,
                n,
                *(counts[(pair, i, d)] for i in (0, 1) for d in (1, -1)),
                sep="\t",
                file=f,
            )
    with (CHECK / "affected.tsv").open("w", encoding="utf-8") as f:
        print("row x y only last".replace(" ", "\t"), file=f)
        for e in changed:
            print(audit.refs[e.query].row, *e.pair, *e.effects(), sep="\t", file=f)
    if replay:
        audit.replay(changed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    CHECK.mkdir(exist_ok=True)
    subprocess.run(
        [compile_study("audit_changes"), TRAIN, TEST, CHECK / "per-link.tsv"],
        check=True,
    )
    data = Audit(
        cards(PRIMARY, "test", "full"),
        *source(TEST, PRIMARY),
        read(TRAIN / "edge.words"),
        read(TRAIN / "again.words"),
    )
    tables(data, replay=args.replay)
