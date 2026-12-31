"""Compare frozen, unprompted lists with ZL3b. Keep raw hit locations local."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from itertools import pairwise, permutations
from math import factorial, perm, prod
from multiprocessing import get_context
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.voynich.grammar import pieces

from .data import CUTS, PANELS, SOURCE, WORK, Text, divide, lines, windows
from .matrix import Matrix
from .write import languages, load

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from .data import Line, Records, Rows
    from .write import Predictions

type Values = tuple[str | int, ...]
type Expected = dict[str, float]
RESULTS = Path(__file__).parent / "results"
HEADERS = {
    "open": "panel level rule budget offers targets eligible hits clear occurrences shuffled fixed",
    "space": "panel level length targets hits possible",
    "inventory": "panel lines words types new_words new_pairs new_triples new_lines",
    "hits": "panel level rule rank form locus",
    "length": "panel rule length offers hits internal_hits repeated",
}


def bag_probability(row: Line) -> float:
    """Each distinct order of a multiset has equal probability."""
    return prod(factorial(n) for n in Counter(row).values()) / factorial(len(row))


def order_expect(
    rows: Rows, forms: set[str], *, letters: bool, fixed: bool
) -> Expected:
    """Calculate expected occurrences of whole words or lines under uniform rearrangement."""

    def key(row: Line) -> Line:
        if len(row) < 2:
            return row
        return (row[0], *sorted(row[1:-1]), row[-1]) if fixed else tuple(sorted(row))

    mass: dict[Line, float] = defaultdict(float)
    for row in rows:
        mass[key(row)] += bag_probability(row[1:-1] if fixed else row)
    return {
        s: mass.get(key(pieces(s) if letters else tuple(s.split())), 0.0) for s in forms
    }


def window_expect(rows: Rows, k: int, *, fixed: bool) -> Expected:
    """Sum weights of consecutive k-placements over permutations of labelled slots."""
    mass: Expected = defaultdict(float)
    for row in rows:
        if len(row) < k:
            continue
        middle = row[1:-1] if fixed else row
        if fixed and len(row) == k:
            mass[" ".join(row)] += 1.0  # k=2,3, so at most one free word.
            continue
        weight = 1 / perm(len(middle), k - 1)
        for pattern in permutations(middle, k):
            mass[" ".join(pattern)] += weight
        if fixed:
            for p in permutations(middle, k - 1):
                mass[" ".join((row[0], *p))] += weight
                mass[" ".join((*p, row[-1]))] += weight
    return mass


def items(row: Line, level: str) -> Iterator[str]:
    """Targets have to be exact and consecutive."""
    if level == "line":
        if len(row) >= 3:
            yield " ".join(row)
    elif level == "word":
        yield from row
    else:
        k = 3 if level == "triple" else 2
        for part in windows(row, k):
            yield " ".join(part)


class Task:
    """A held-out inventory for one size of unit."""

    def __init__(self, train: Text, test: Records, level: str, forms: set[str]) -> None:
        """Verify novelty and compute the exact controls before tabulating hits."""
        self.train = train
        self.level = level
        old = {s for row in train.rows for s in items(row, level)}
        if forms & old:
            raise ValueError(f"Direct copy in {level}")
        self.targets: Counter[str] = Counter()
        self.loc: dict[str, str] = {}
        self.clear: set[str] = set()
        for r in test:
            for s in items(r.line, level):
                if s not in old:
                    self.targets[s] += 1
                    self.loc.setdefault(s, r.name)
                    if r.clear:
                        self.clear.add(s)
        if level in {"word", "line"}:
            data = (
                [pieces(w) for r in test for w in r.line]
                if level == "word"
                else [r.line for r in test if len(r.line) >= 3]
            )
            self.shuffle = order_expect(
                data, forms, letters=level == "word", fixed=False
            )
            self.fixed = order_expect(data, forms, letters=level == "word", fixed=True)
        else:
            k = 3 if level == "triple" else 2
            self.shuffle = window_expect(lines(test), k, fixed=False)
            self.fixed = window_expect(lines(test), k, fixed=True)

    def eligible(self, rule: str) -> int:
        """Compute an upper bound from membership and edge counts, before ranking."""
        if self.level == "pair":
            return sum(
                all(w in self.train.words for w in s.split()) for s in self.targets
            )
        if self.level == "inherit":
            return sum(
                sum(w in self.train.words for w in s.split()) == 1 for s in self.targets
            )
        if self.level == "triple":
            return sum(
                all(w in self.train.words for w in s.split())
                and sum(e not in self.train.pairs for e in pairwise(s.split()))
                == int(rule[0])
                for s in self.targets
            )
        return len(self.targets)

    def result(self, rule: str, forms: list[str]) -> Iterator[Values]:
        """Report distinct forecasts, distinct matches and weighted occurrences."""
        if len(forms) != len(set(forms)):
            raise ValueError("Duplicate output")
        eligible = self.eligible(rule)
        for k in CUTS:
            top = forms[:k]
            matches = self.targets.keys() & set(top)
            yield (
                self.level,
                rule,
                k,
                len(top),
                len(self.targets),
                eligible,
                len(matches),
                len(matches & self.clear),
                sum(self.targets[s] for s in matches),
                f"{sum(self.shuffle.get(s, 0.0) for s in top):.7f}",
                f"{sum(self.fixed.get(s, 0.0) for s in top):.7f}",
            )


def lengths(text: Text, task: Task, rule: str, forms: list[str]) -> Iterator[Values]:
    """Separate hits occurring inside longer training rows and measure repetition."""
    embedded = task.targets.keys() & set(forms)
    old = {
        " ".join(p)
        for row in text.rows
        for k in {s.count(" ") + 1 for s in embedded}
        for p in windows(row, k)
    }
    counts: dict[int, Counter[str]] = defaultdict(Counter)
    for s in forms:
        seq = s.split()
        c = counts[len(seq)]
        c["offers"] += 1
        c["hits"] += int(s in embedded)
        c["inside"] += int(s in embedded and s in old)
        c["repeat"] += int(any(x == y for x, y in pairwise(seq)))
    for n, c in sorted(counts.items()):
        yield rule, n, c["offers"], c["hits"], c["inside"], c["repeat"]


def reach(text: Text, task: Task, forecast: Predictions) -> Iterator[Values]:
    """Count the distinct rows admitted before ranking."""
    targets: dict[int, set[Line]] = defaultdict(set)
    for s in task.targets:
        row = tuple(s.split())
        targets[len(row)].add(row)
    for name, graph in languages(text, forecast):
        for placed in (False, True):
            sizes = graph.sizes(placed=placed)
            for n in sorted(sizes.keys() | targets.keys()):
                rows = targets[n]
                yield (
                    name + ("-placed" if placed else ""),
                    n,
                    len(rows),
                    sum(graph.accepts(r, placed=placed) for r in rows),
                    sizes.get(n, 0),
                )
    matrix = Matrix(text.rows)
    for n, rows in sorted(targets.items()):
        yield "all-distances", n, len(rows), sum(map(matrix.accepts, rows)), "-"
    for i, layer in enumerate(matrix.layers(3), 1):
        sizes = Counter(map(len, layer))
        for n in sorted(sizes.keys() | targets.keys()):
            rows = targets[n]
            yield f"step{i}", n, len(rows), len(rows.intersection(layer)), sizes[n]


def frozen(work: Path, panel: str) -> Predictions:
    """Check the frozen digest even for follow-up uses of the original lists."""
    hashes = Path(__file__).with_name("forecasts.sha256").read_text().splitlines()
    digest = sha256((work / f"{panel}.tsv").read_bytes()).hexdigest()
    if f"{digest}  {panel}.tsv" not in hashes:
        raise ValueError(f"Forecast differs from the study for {panel}")
    return load(work, panel)


def evaluate(job: tuple[Path, Path, str]) -> dict[str, list[Values]]:
    """Check the frozen digest, then score a fold."""
    source, work, panel = job
    forecast = frozen(work, panel)
    train, test = divide(source, panel)
    text = Text(lines(train))
    tables: dict[str, list[Values]] = defaultdict(list)
    sizes: dict[str, int] = {}
    for level, rules in forecast.items():
        task = Task(text, test, level, {s for r in rules.values() for _, s in r})
        sizes[level] = len(task.targets)
        for rule, table in rules.items():
            forms = [s for _, s in table]
            tables["open"].extend(task.result(rule, forms))
            tables["hits"].extend(
                (level, rule, i, s, task.loc[s])
                for i, s in enumerate(forms, 1)
                if s in task.targets
            )
            if level == "line":
                tables["length"].extend(lengths(text, task, rule, forms))
        if level == "line":
            tables["space"].extend(reach(text, task, forecast))
    words = Counter(w for r in test for w in r.line)
    tables["inventory"].append(
        (
            len(test),
            words.total(),
            len(words),
            *(sizes[k] for k in ("word", "pair", "triple", "line")),
        )
    )
    return {key: [(panel, *line) for line in rows] for key, rows in tables.items()}


def save(path: Path, header: str, rows: Iterable[Values]) -> None:
    """Write tab-separated data with a single header."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as stream:
        print(*header.split(), sep="\t", file=stream)
        for row in rows:
            if len(row) != len(header.split()):
                raise ValueError(f"Mismatched fields in {path}")
            print(*row, sep="\t", file=stream)


def main() -> None:
    """Run the scorekeeper separately from proposal generation."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--work", type=Path, default=WORK)
    parser.add_argument("--out", type=Path, default=RESULTS)
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=get_context("spawn")
    ) as pool:
        output = list(pool.map(evaluate, [(args.source, args.work, p) for p in PANELS]))
    for key, header in HEADERS.items():
        dest = args.work if key == "hits" else args.out
        save(dest / f"{key}.tsv", header, (r for tables in output for r in tables[key]))


if __name__ == "__main__":
    main()
