"""Recount paths and word partners, then search unfiltered sample contests."""

from __future__ import annotations

import argparse
import subprocess
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.discover.bridges import read
from ai.training.editions.discover.multiple import KINDS, support
from ai.training.editions.discover.occurrences import associations
from ai.training.editions.discover.trace import Rule
from ai.training.editions.unpaired.checks.overlap import OUT, ROOT, project, texts
from ai.training.editions.unpaired.checks.rekey import STAGES

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.editions.discover.common import Pair, Positions, Words


def edges(x: Words, y: Words, path: Positions) -> set[Pair]:
    """Read each gap from both ends, excluding words shared anywhere in these rows."""
    common = set(x).intersection(y)
    matches = set()
    a = b = 0
    for i, j in (*path, (len(x), len(y))):
        u, v = x[a:i], y[b:j]
        matches.update(zip(u, v, strict=False))
        matches.update(zip(reversed(u), reversed(v), strict=False))
        a, b = i + 1, j + 1
    return {(u, v) for u, v in matches if u not in common and v not in common}


def strongest(values: dict[Pair, Fraction], old: set[Pair]) -> set[Pair]:
    """Accept only reciprocal unique maxima after removing previously used ends."""
    taken = old.copy()
    for side in (0, 1):
        used = {pair[side] for pair in old}
        values = {pair: n for pair, n in values.items() if pair[side] not in used}
    available = set(values)
    for side in (0, 1):
        groups: dict[str, list[tuple[Fraction, Pair]]] = defaultdict(list)
        for pair, value in values.items():
            groups[pair[side]].append((value, pair))
        selected = set()
        for options in groups.values():
            options.sort()
            if len(options) == 1 or options[-1][0] != options[-2][0]:
                selected.add(options[-1][1])
        available.intersection_update(selected)
    return taken | available


class Columns(NamedTuple):
    """Derive value bands directly from the raw projected rows."""

    left: Sequence[Words]
    right: Sequence[Words]
    a: Counter[str]
    b: Counter[str]
    value: dict[str, int]
    uncommon: set[str]

    @classmethod
    def prepare(cls, left: Sequence[Words], right: Sequence[Words]) -> Columns:
        """Count one exposure per passage for each spelling."""
        a, b = (Counter(w for row in rows for w in set(row)) for rows in (left, right))
        n = max(len(left), len(right))
        frequencies = a | b
        weights = {
            w: n.bit_length() - f.bit_length() + 1 for w, f in frequencies.items()
        }
        uncommon = {w for w, f in frequencies.items() if f <= n // 32}
        return cls(left, right, a, b, weights, uncommon)

    def reconstruct(
        self, rule: Rule, path: Path
    ) -> tuple[dict[int, int], int, dict[Pair, Fraction]]:
        """Repeat every accepted path with the separate Python alignment routine."""
        pairs: dict[int, int] = {}
        votes: Counter[Pair] = Counter()
        anchors = 0
        for i, j, positions in associations(path):
            x, y = self.left[i], self.right[j]
            matches = rule.compare(x, y).path
            rare = [
                (x[a], y[b])
                for a, b in matches
                if x[a] in self.uncommon and y[b] in self.uncommon
            ]
            if matches != positions or any(
                len({s[side] for s in rare}) < 2 for side in (0, 1)
            ):
                raise ValueError(f"Invalid selected path {path} {i} {j}")
            pairs[i] = j
            anchors += len(matches)
            votes.update(edges(x, y, matches))
        rates = {
            (x, y): Fraction(n, self.a[x] + self.b[y])
            for (x, y), n in votes.items()
            if n >= 2
        }
        return pairs, anchors, rates

    def write(self, path: Path, partners: set[Pair], stride: int) -> None:
        """Feed the exhaustive checker numeric symbols only, with no proposed rows."""
        ids = {word: i for i, word in enumerate(sorted(self.value), 1)}
        links = {x: ids[y] for x, y in partners}
        with path.open("w", encoding="ascii") as f:
            print(len(ids), len(self.left), len(self.right), stride, file=f)
            for word in ids:
                print(
                    self.value[word],
                    int(word in self.uncommon),
                    links.get(word, 0),
                    file=f,
                )
            for rows in (self.left, self.right):
                for row in rows:
                    print(len(row), *(ids[w] for w in row), file=f)


def compile_contest(folder: Path) -> Path:
    """Build the independent exhaustive comparison."""
    command = folder / "contest"
    src = Path(__file__).with_name("contest.cpp")
    subprocess.run(
        ["g++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror", src, "-o", command],
        check=True,
    )
    return command


def contest(
    program: Path,
    data: Columns,
    known: set[Pair],
    accepted: dict[int, int],
    stride: int = 997,
) -> tuple[int, int, int]:
    """Require exact agreement for sampled rows, including unpaired rows."""
    sample = program.parent / "inputs"
    data.write(sample, known, stride)
    with sample.open("rb") as f:
        report = subprocess.check_output([program], stdin=f).splitlines()
    ordered = [
        (s, i)
        for s, rows in enumerate((data.left, data.right))
        for i in range(0, len(rows), stride)
    ]
    check = (accepted, {j: i for i, j in accepted.items()})
    offered = comparisons = 0
    for (side, row), line in zip(ordered, report, strict=True):
        s, i, j, n = map(int, line.split())
        if (s, i, j) != (side, row, check[side].get(row, -1)):
            raise ValueError(f"Different reciprocal choice for side {side}, row {row}")
        offered += j >= 0
        comparisons += n
    return len(ordered), offered, comparisons


def audit(pair: str, program: Path) -> None:
    """Check projections, then replay all three stages without reading any key."""
    root = ROOT / "cohort" / pair
    align = root / "align"
    columns = []
    for side in ("left.txt", "right.txt"):
        rows = list(project(texts(root / side), letters=True))
        with (align / side).open(encoding="utf-8") as f:
            for row, line in zip(rows, f, strict=True):
                if " ".join(row) + "\n" != line:
                    raise ValueError(f"Different projected {side} in {pair}")
        columns.append(rows)
    data = Columns.prepare(*columns)
    known: set[Pair] = set()
    for name, words in zip(STAGES, ("edge", "again", "third"), strict=True):
        rule = Rule("literal", known, data.value, 0)
        pairs, anchors, rates = data.reconstruct(rule, align / f"{name}.rows")
        if name != "third" and rates != support(
            align / f"{name}.counts", KINDS["edge"]
        ):
            raise ValueError(f"Different gap counts in {pair} {name}")
        learned = strongest(rates, known)
        if learned != read(align / f"{words}.words"):
            raise ValueError(f"Different links in {pair} {name}")
        counts = contest(program, data, known, pairs)
        print(
            pair, name, len(pairs), anchors, len(learned), *counts, sep="\t", flush=True
        )
        known = learned


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pairs", nargs="+")
    flags = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as temp:
        exe = compile_contest(Path(temp))
        print(
            "pair\tstage\taccepted\tanchors\tlinks\tsampled\tpaired\tcomparisons",
            flush=True,
        )
        for item in flags.pairs:
            audit(item, exe)
