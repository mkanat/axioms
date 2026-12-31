"""Compare uses of one spelling without any supplied readings."""

from __future__ import annotations

from collections import defaultdict
from functools import cache
from itertools import combinations_with_replacement, permutations
from statistics import mean
from typing import TYPE_CHECKING, NamedTuple

from ai.training.allpairs.uses.global_pairs import COUNT
from ai.training.allpairs.uses.matrix import Cell, columns, overlap, transpose
from ai.training.allpairs.uses.sample import TEMP, cues, option, pages
from ai.training.completion.index import Index
from ai.training.homographs.panel import ROOT
from ai.training.homographs.study import judgments

if TYPE_CHECKING:
    from ai.training.homographs.panel import Use


type Table = dict[int, dict[int, int]]
type Scores = tuple[int, ...]
type Questions = dict[tuple[str, int], list[Scores]]
type Context = frozenset[int]
METHODS = (
    "literal",
    "offsets",
    "global_sets",
    "global_counts",
    "witness",
    "third",
    "best",
    "all",
    "shuffle",
    "shuffle_third",
    "shuffle_best",
    "shuffle_all",
    "sizes",
    "third_sizes",
)


def globals_for(split: str) -> Table:
    """Load packed observations."""
    table: Table = defaultdict(dict)
    with (TEMP / f"{split}.tsv").open(encoding="utf-8") as rows:
        for line in rows:
            x, y, v = map(int, line.split())
            table[x][y] = v
    return table


def similarities(
    index: Index, table: Table, name: int, wanted: set[int]
) -> dict[tuple[int, int], Scores]:
    """Read the requested projection of the full training matrix."""
    cols = columns(index, name)
    offsets: dict[int, set[int]] = defaultdict(set)
    for d, col in cols.items():
        for w in col.values():
            if w in wanted:
                offsets[w].add(d)
    real = Cell(transpose(cols), wanted)
    null = Cell(transpose(cols, shuffle=True), wanted)
    values: dict[tuple[int, int], Scores] = {}
    print(
        index.words[name],
        "groups",
        real.best.sizes(),
        real.all.sizes(),
        null.best.sizes(),
        null.all.sizes(),
    )
    components: dict[int, list[int]] = defaultdict(list)
    for w in real.best.parent:
        components[real.best.root(w)].append(w)
    # Describe the three largest automatically induced groups.
    for group in sorted(
        components.values(), key=lambda group: (-len(group), min(group))
    )[:3]:
        leaders = sorted(group, key=lambda w: (-len(real.witnesses[w]), w))[:6]
        print(
            index.words[name], "group", len(group), *(index.words[w] for w in leaders)
        )
    for x, y in combinations_with_replacement(sorted(wanted), 2):
        a, b = offsets[x], offsets[y]
        v = table[x].get(y, 0) if x != y else COUNT * index.frequency(x) + 1
        m, n = len(real.witnesses.get(x, ())), len(real.witnesses.get(y, ()))
        left, right = len(real.links.get(x, ())), len(real.links.get(y, ()))
        score = (
            int(x == y),
            overlap(len(a & b), len(a), len(b)),
            (v % COUNT).bit_count(),
            overlap(v // COUNT, index.frequency(x), index.frequency(y)),
            *real.compare(x, y),
            *null.compare(x, y),
            overlap(min(m, n), m, n),
            overlap(min(left, right), left, right),
        )
        values[(x, y)] = values[(y, x)] = score
    print(
        index.words[name], len(wanted), len(real.links), len(real.witnesses), flush=True
    )
    return values


def redact(a: Context, b: Context, c: Context) -> tuple[Context, Context, Context]:
    """Remove every repeated cue across the three uses."""
    common = (a & b) | (a & c) | (b & c)
    return a - common, b - common, c - common


class Trial(NamedTuple):
    """A comparison and the methods with evidence for both pairs."""

    votes: Scores
    both: tuple[bool, ...]


def evaluate(
    index: Index,
    table: Table,
    name: int,
    uses: list[Use],
    labels: dict[str, int],
) -> dict[str, Questions]:
    """Score all ordered comparisons for one spelling."""
    reports: dict[str, Questions] = defaultdict(
        lambda: defaultdict[(tuple[str, int], list[Scores])](list)
    )
    contexts = {u.key: frozenset(cues(index, name, u)) for u in uses}
    values = similarities(index, table, name, set().union(*contexts.values()))

    @cache
    def pair(a: Context, b: Context) -> Scores:
        if not a or not b:
            return (0,) * len(METHODS)
        return tuple(
            map(sum, zip(*(values[(x, y)] for x in a for y in b), strict=True))
        )

    def trial(a: Context, b: Context, c: Context) -> Trial:
        left, right = pair(a, b), pair(a, c)
        m, n = max(1, len(c)), max(1, len(b))
        votes = tuple(
            (x * m > y * n) - (x * m < y * n) for x, y in zip(left, right, strict=True)
        )
        both = tuple(x > 0 and y > 0 for x, y in zip(left, right, strict=True))
        return Trial(votes, both)

    strict_uses: set[str] = set()
    for u, v, w in permutations(uses, 3):
        label = labels[u.key]
        if not label or label != labels[v.key] or label != -labels[w.key]:
            continue
        key = index.words[name], label
        a, b, c = contexts[u.key], contexts[v.key], contexts[w.key]
        reports["all"][key].append(trial(a, b, c).votes)
        test = trial(*redact(a, b, c))
        reports["redacted"][key].append(test.votes)
        if u.original == v.original == w.original:
            strict_uses.update([u.key, v.key, w.key])
            reports["strict"][key].append(test.votes)
            if test.both[3] and test.both[4]:
                reports["shared"][key].append(test.votes)
            if test.both[3] and test.both[5]:
                reports["third_shared"][key].append(test.votes)

    if len(reports["strict"]) == 2:
        print(index.words[name], "used", len(strict_uses))
    return reports


def report(condition: str, questions: Questions) -> None:
    """Average within each reading, then across readings and spellings."""
    keys = sorted((w, k) for w, k in questions if (w, -k) in questions)
    rows = [questions[key] for key in keys]
    print(condition, len(keys) // 2, sum(map(len, rows)))
    if not keys:
        return
    baseline = METHODS.index("global_counts")
    for i, method in enumerate(METHODS):
        scores = [50 + 50 * mean(v[i] for v in row) for row in rows]
        ties = 100 * mean(mean(v[i] == 0 for v in row) for row in rows)
        gain = sum(v[i] > v[baseline] for row in rows for v in row)
        loss = sum(v[i] < v[baseline] for row in rows for v in row)
        print(method, f"{mean(scores):.2f}", f"{ties:.2f}", gain, loss)
    for j in range(0, len(rows), 2):
        print(
            keys[j][0],
            len(rows[j]) + len(rows[j + 1]),
            *(
                f"{50 + 50 * mean(mean(v[i] for v in row) for row in rows[j : j + 2]):.2f}"
                for i in [3, 4, 5, 6]
            ),
        )


def main() -> None:
    """Read one panel and score."""
    split = option()
    index = Index(ROOT / "index")
    table = globals_for(split)
    sample = pages(index, split)
    labels = judgments({u.key for uses in sample.values() for u in uses}, split)
    reports: dict[str, Questions] = {
        k: defaultdict(list)
        for k in ("all", "redacted", "strict", "shared", "third_shared")
    }
    for name, uses in sample.items():
        for key, questions in evaluate(index, table, name, uses, labels).items():
            reports[key].update(questions)
    for condition, questions in reports.items():
        report(condition, questions)


if __name__ == "__main__":
    main()
