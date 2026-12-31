"""Separate first elections from new evidence for the chosen pair itself."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.meaning.discover import build, run
from ai.training.descriptions.meaning.prepare import WORK
from ai.training.descriptions.meaning.reserve import strict_pair
from ai.training.descriptions.meaning.write.effects import records
from ai.training.descriptions.meaning.write.score import text_table

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.descriptions.meaning.write.effects import Pair, Trace
    from ai.training.descriptions.meaning.write.score import Table


class History(NamedTuple):
    """A final winner and the earlier alignment evidence it could have used."""

    data: Trace

    def number(self, k: str) -> int:
        """Read an exact article count or binary condition."""
        return int(self.data[k])

    @property
    def first(self) -> int:
        """First election, independent of whether an observation was new."""
        return self.number("first")

    @property
    def key(self) -> Pair:
        """Ordered intervals of the partnership."""
        return self.data["source"], self.data["target"]

    @property
    def strict(self) -> bool:
        """No run of three common letters."""
        x, y = self.key
        return strict_pair(x.replace(" ", ""), y.replace(" ", ""))

    def observed(self, left: int, right: int) -> tuple[bool, bool]:
        """Check offsets of the shared Mass relative to X and Y, in that order."""
        if not left or not right:
            raise ValueError("No overlapping positions")
        if abs(left) > 4 or abs(right) != 1:
            return False, False
        # The record counts intervals from the Mass. Queries count from the interval.
        index = abs(left) - 1 + 4 * int(left < 0) + 8 * int(right < 0)
        test = 1 << index
        actual = any(self.number(f"shapes{k}") & test for k in (1, 2, 3))
        preferred = (left, right) == (-self.number("dx"), -self.number("dy"))
        return actual, preferred

    def scopes(self) -> Iterator[str]:
        """Contrast a change to this pair with a change only in its rivals."""
        yield "all"
        yield "first_" + str(self.first)
        if self.first > 1:
            yield "later"
            if self.number("keep_direct"):
                yield "later_rivals"
            else:
                yield "later_needs_own"
                if self.number("direct_threshold"):
                    yield "later_needs_own_rank"
            if not self.number("changed"):
                yield "later_no_new_hit"
        if not self.number("keep_direct"):
            yield "needs_changed"
        if not self.number("keep_earlier"):
            yield "needs_last"
        if self.number("keep_changed"):
            yield "changed_enough"
        if self.number("keep_separate"):
            yield "separate_enough"
        if not self.number("keep_together"):
            yield "needs_separate"
        yield from self.literal_support()

    def literal_support(self) -> Iterator[str]:
        """Distinguish missing observations from singletons absent at the ballot."""
        literal = self.number("literal")
        if not literal:
            yield "no_literal"
        elif literal == 1:
            yield "one_literal"
        elif self.first > 1:
            yield "later_recurrent_literal"

    def sizes(self) -> Iterator[str]:
        """Track absolute article support separately from a count of choices."""
        yield from self.scopes()
        if self.strict:
            yield from ("strict_" + s for s in self.scopes())


type Details = dict[tuple[str, str], History]


def read_history(root: Path) -> Details:
    """Read and validate a final discovery audit."""
    table = {}
    for row in records(root / "history.tsv"):
        item = History(row)
        if item.key in table:
            raise ValueError(f"Duplicate {item.key}")
        if item.observed(-item.number("dx"), -item.number("dy")) != (True, True):
            raise ValueError("Lost elected position")
        table[item.key] = item
    return table


def summarize(root: Path) -> None:
    """Append independent outcome groups after the discovery audit."""
    table = read_history(root)
    groups: dict[str, Counter[str]] = defaultdict(Counter)
    keys = ("literal", "changed", "second", "third", "no_alpha", "separate")
    fields = (
        "offered_x",
        "offered_y",
        "aligned",
        "fresh_anchor",
        "fresh_shape",
        "fresh_both",
        "match",
    )
    for row in records(root / "usage.tsv"):
        item = table.pop((row["source"], row["target"]), None)
        if item is None:
            continue
        evidence = {key: item.number(key) for key in keys}
        reserved = {key: int(row[key]) for key in fields}
        reserved["present"] = int(row["aligned"]) + int(row["unaligned"])
        for scope in item.sizes():
            c = groups[scope]
            c["pairs"] += 1
            for key, value in (evidence | reserved).items():
                c[key] += int(value > 0)
                c[key + "_articles"] += value
    if table:
        raise ValueError("Missing held-out usage")
    outcomes: Table = [
        {"scope": label, **dict(counts)} for label, counts in sorted(groups.items())
    ]
    text_table(root / "lineage.tsv", outcomes)
    print(len(groups), "separate bands including overlapping comparisons")


def main() -> None:
    """Recover earlier observations and optionally relate them to later uses."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("train", "dev"))
    parser.add_argument("--summary", action="store_true")
    args = parser.parse_args()
    root = WORK / args.split
    if args.summary:
        summarize(root)
    else:
        (WORK / "lineage").mkdir(parents=True, exist_ok=True)
        run(build("lineage/trace"), root, root / "history.tsv")
        print(len(read_history(root)), "final records checked")


if __name__ == "__main__":
    main()
