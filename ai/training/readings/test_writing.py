"""Replay every writing rule independently after the test, including tied partners."""

# ruff: file-ignore[pytest-unittest-assertion]
from __future__ import annotations

import csv
import subprocess
from collections import Counter, defaultdict
from itertools import takewhile
from pathlib import Path
from statistics import fmean
from struct import pack
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple
from unittest import TestCase

from ai.training.readings import corpus, records, writing
from ai.training.readings.test_readings import SHARDS, WINDOWS, mass

if TYPE_CHECKING:
    from collections.abc import Iterator

type Frame = dict[int, str]
QUERY = [{i - 6: w for i, w in enumerate(s.casefold().split())} for s in WINDOWS]


def sites() -> Iterator[Frame]:
    """Add enough distinct observed successors to force actual truncation."""
    lines = [s for shard in SHARDS for s in shard] + [
        "red orbit " + s for s in "abcdefghijklmnop"
    ]
    for text in lines:
        row = text.casefold().split()
        for i, x in enumerate(row):
            if x == "orbit":
                yield {d: mass(row, i + d) for d in range(-6, 7)}


def supply(root: Path) -> dict[str, int]:
    """Encode these tiny raw sites directly in the stream format for write.cpp."""
    rows = list(sites())
    ids = {"": 0}
    for row in rows:
        for s in row.values():
            ids.setdefault(s, len(ids))
    tag: dict[str, int] = {}
    with (root / "toy.views").open("w", encoding="ascii") as f:
        print(1, file=f)
        for i, line in enumerate(QUERY):
            for d, s in line.items():
                tag.setdefault(s, 1 + 13 * i + 6 + d)
                count = sum(r[0] == s for r in rows) if d == 0 else 1
                print(ids[s], count, int(s.isalpha()), file=f)
    with (root / "toy.00.rows").open("wb") as f:
        f.write(pack("I", len(rows)))
        for i, row in enumerate(rows):
            f.write(
                pack(
                    "II12B",
                    i,
                    ids[row[1]],
                    *(tag.get(x, 0) for d, x in row.items() if d),
                )
            )
    (root / "toy.text").write_text("\n".join(WINDOWS) + "\n", encoding="utf-8")
    (root / "toy.partners").write_text(
        "".join(f"0 {v} 0 15 7 7 7 7 7 7 7\n" for v in ("left", "hole")),
        encoding="ascii",
    )
    return ids


class Site(NamedTuple):
    """Keep the raw evidence before deciding which length to prefer."""

    length: int
    own: tuple[bool, ...]
    private: tuple[bool, ...]


def observations(view: str, u: int, ids: dict[str, int]) -> dict[int, list[Site]]:
    """Enumerate all eligible training successors directly in the tiny corpus."""
    sides = [range(-1, -7, -1)]
    if view == "hole":
        sides.append(range(2, 7))
    columns = [d for side in sides for d in side]
    cues = [
        {row[d] for d in columns if row[d].isalpha() and row[d] != "orbit"}
        for row in QUERY
    ]
    seen = Counter(c for bag in cues for c in bag)
    by: dict[int, list[Site]] = defaultdict(list)
    for row in sites():
        if not row[1]:
            continue
        common = [bag.intersection(row[d] for d in columns) for bag in cues]
        length = sum(
            len(list(takewhile(lambda d, r=row: r[d] == QUERY[u][d], side)))
            for side in sides
        )
        by[ids[row[1]]].append(
            Site(
                length,
                tuple(map(bool, common)),
                tuple(any(seen[w] == 1 for w in words) for words in common),
            )
        )
    return by


def listings(view: str, u: int, ids: dict[str, int]) -> writing.Lists:
    """Sort all eligible training successors in ordinary Python."""
    ranks: dict[tuple[str, int], dict[int, tuple[int, ...]]] = defaultdict(dict)
    for x, obs in observations(view, u, ids).items():
        size = max(o.length for o in obs)
        best = [o for o in obs if o.length == size]
        prior = (len(obs), -x)
        alone = sum(o.own[u] for o in obs)
        focused = (size, sum(o.own[u] for o in best), len(best), alone)
        ranks[("pool", -1)][x] = prior
        ranks[("solo", -1)][x] = (alone, *prior)
        ranks[("run", -1)][x] = (size, len(best), *prior)
        ranks[("focused", -1)][x] = (*focused, *prior)
        for j in range(4):
            if j == u:
                continue
            partner = sum(o.own[j] for o in obs)
            joint = sum(o.private[u] and o.private[j] for o in obs)
            combined = sum(o.private[u] and o.private[j] for o in best)
            ranks[("joint", j)][x] = (joint, alone, *prior)
            ranks[("reciprocal", j)][x] = (min(alone, partner), alone, *prior)
            ranks[("combined", j)][x] = (size, combined, *focused[1:], *prior)
            ranks[("tied", j)][x] = (*focused, partner, *prior)
    return {
        m: tuple(sorted(scores, key=scores.__getitem__, reverse=True)[:10])
        for m, scores in ranks.items()
    }


class WritingChecks(TestCase):
    """Check placement priorities, list order, aggregation and missing evidence."""

    def test_lists(self) -> None:
        """Compare all sealed lists and top-ten partner averages with direct counts."""
        with TemporaryDirectory(
            dir=corpus.OUT if corpus.OUT.exists() else None
        ) as name:
            root = Path(name)
            ids = supply(root)
            subprocess.run(
                [records.compile_program("write", root), root / "toy", "1"], check=True
            )
            hits: dict[str, list[bool]] = defaultdict(list)
            with (root / "toy.next").open(encoding="ascii") as f:
                for v in ("left", "hole"):
                    for u in range(4):
                        expected = listings(v, u, ids)
                        self.assertEqual(writing.predictions(f, 0, v, u), expected)
                        hits[v].extend(
                            ids[QUERY[u][1]] in expected[("reciprocal", j)]
                            for j in range(4)
                            if j != u
                        )
                self.assertEqual(next(f, None), None)
            writing.report(root, "toy", linked=False)
            with (root / "toy.writing").open(encoding="ascii") as f:
                table = {
                    line["view"]: float(line["ten"])
                    for line in csv.DictReader(f, delimiter="\t")
                    if line["set"] == "all" and line["rule"] == "reciprocal.near"
                }
            self.assertEqual(
                table, {v: round(100 * fmean(x), 4) for v, x in hits.items()}
            )

    def test_averaging(self) -> None:
        """Give partial credit to a tied partner without rescuing an empty proposal."""
        ranks: writing.Lists = {(m, -1): () for m in writing.SINGLE}
        for m in writing.PAIRED:
            ranks[(m, 1)] = (1,)
            ranks[(m, 2)] = (4, 1)
            ranks[(m, 3)] = ()
        outcomes = writing.hits(
            0, [1, 2, 3, 4], ranks, {"all": 7, "two": 5, "empty": 4}
        )
        self.assertEqual(outcomes["reciprocal.all"], writing.Hit(1 / 3, 2 / 3, 2 / 3))
        self.assertEqual(outcomes["combined.two"], writing.Hit(0.5, 0.5, 0.5))
        for m in (*writing.SINGLE, "joint.empty"):
            self.assertEqual(outcomes[m], writing.Hit(0, 0, 0))
