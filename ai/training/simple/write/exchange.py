"""Check an independently learned source change against every matching opening."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.write.decisions import Ledger
from ai.training.simple.write.prepare import PARTS, SOURCE, WORK
from ai.training.simple.write.run import path

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.simple.write.decisions import Article, Row

CLAIMS = SOURCE / "mobility" / "claims"


class Change(NamedTuple):
    """A source occurrence and the proposed replacement learned elsewhere."""

    at: int
    x: Row
    y: Row
    depth: int
    passed: int
    retained: int
    total: int

    def groups(self) -> Iterator[str]:
        """Report both weaker and stronger evidence at the same source position."""
        yield "preferred"
        if 2 * self.passed > self.total:
            yield "majority"
            if self.passed >= 2:
                yield "two"
            if self.passed >= 3:
                yield "three"


class Placement(NamedTuple):
    """One proposed Mass, the known words of Y and the agreement preceding X."""

    word: int
    change: Change
    known: int
    left: int

    def when(self) -> str:
        """Name the relationship of X and Y at the visible edge."""
        if self.known == 0:
            return "enter"
        if self.known == len(self.change.y):
            return "after"
        return "during"

    def order(self) -> tuple[int, ...]:
        """Break ties using only the prior evidence and location."""
        x = self.change
        return (self.left + self.known, self.known, x.depth, x.passed, -x.total, -x.at)


def claims(file: Path, ids: dict[str, int]) -> dict[int, list[Change]]:
    """Attach ordinary-only proposals to the correct visible source article."""
    table: defaultdict[int, list[Change]] = defaultdict(list)
    with file.open(encoding="utf-8") as f:
        for line in f:
            page, at, x, y, depth, yes, no, n = line.rstrip("\n").split("\t")
            item = Change(
                int(at),
                tuple(map(ids.__getitem__, x.split())),
                tuple(map(ids.__getitem__, y.split())),
                int(depth),
                int(yes),
                int(no),
                int(n),
            )
            if item.retained >= item.passed or item.passed > item.total:
                raise ValueError("Expected more changes than retentions")
            table[int(page)].append(item)
    return table


def proposals(
    a: Row, prefix: Row, origin: Row, changes: list[Change]
) -> Iterator[Placement]:
    """Use a visible agreement before X or an exact Start on both sides."""
    cut = len(prefix)
    for c in changes:
        i = c.at
        for k in range(min(cut, len(c.y)) + 1):
            if k == 0 and origin[:2] != (i, cut):
                continue
            if prefix[cut - k :] != c.y[:k]:
                continue
            left = 0
            while (
                left < min(i, cut - k) and a[i - left - 1] == prefix[cut - k - left - 1]
            ):
                left += 1
            if left == i == cut - k:
                left += 1
            if not left:
                continue
            if k < len(c.y):
                reply = c.y[k]
            else:
                j = i + len(c.x)
                reply = a[j] if j < len(a) else 0
            yield Placement(reply, c, k, left)


def choose(proposed: Iterator[Placement]) -> dict[tuple[str, str], Placement]:
    """Make one choice for each condition before looking for the reference answer."""
    selected: dict[tuple[str, str], Placement] = {}
    for p in proposed:
        for key in p.change.groups():
            for place in ("all", p.when()):
                pair = (key, place)
                old = selected.get(pair)
                if old is None or p.order() > old.order():
                    selected[pair] = p
    return selected


TOTALS = ("n", "changes", "hits", "control", "gain", "loss", "full")


def account(
    a: Article,
    changes: list[Change],
    result: dict[tuple[str, str, str], Counter[str]],
    pages: dict[tuple[str, str, str], set[int]],
) -> None:
    """Assess each change against its own paired and independent alternatives."""
    for x in changes:
        if a.source[x.at : x.at + len(x.x)] != x.x:
            raise ValueError("Source drifted")
    for cut, origin in enumerate(a.trace):
        choices = choose(proposals(a.source, a.text[:cut], origin, changes))
        if not choices:
            continue
        later = a.text[cut:]
        goal = later[0] if later else 0
        for (rule, place), p in choices.items():
            target = p.change.y[p.known :]
            for method in ("base", "paired", "copy"):
                label = rule, place, method
                pages[label].add(a.page)
                t = result[label]
                control = a.points[cut][a.labels[method]]
                won = p.word == goal
                t["n"] += 1
                t["hits"] += won
                t["changes"] += p.word != control
                t["control"] += control == goal
                t["gain"] += won and control != goal
                t["loss"] += not won and control == goal
                t["full"] += later[: len(target)] == target if target else won


def main() -> None:
    """Test these single-step changes without letting them affect subsequent claims."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=PARTS)
    parser.add_argument(
        "--local",
        action="store_true",
        help="require training witnesses between the same two neighbors",
    )
    args = parser.parse_args()
    part = args.part
    data = Ledger(WORK / part, WORK / f"{part}.questions")
    folder = CLAIMS / "different" if part.startswith("different-") else CLAIMS
    split = part.removeprefix("different-")
    method = "local" if args.local else "majority"
    table = claims(folder / f"{split}.{method}.tsv", data.ids)
    if args.local and any(
        "two" not in c.groups() for row in table.values() for c in row
    ):
        raise ValueError("Inadequate local support")
    counts: defaultdict[tuple[str, str, str], Counter[str]] = defaultdict(Counter)
    pages: defaultdict[tuple[str, str, str], set[int]] = defaultdict(set)
    for a in data:
        account(a, table.pop(a.page, []), counts, pages)
    if table:
        raise ValueError("Missing proposed sources")
    file = path(data.prefix, "local.tsv" if args.local else "exchange.tsv")
    with file.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(("rule", "stage", "method", "pages", *TOTALS))
        for k, r in sorted(counts.items()):
            if args.local and k[0] != "two":
                continue
            writer.writerow((*k, len(pages[k]), *(r[name] for name in TOTALS)))
    print(file)


if __name__ == "__main__":
    main()
