"""Open held references only after all choices have been written."""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
from itertools import batched
from math import sqrt
from statistics import fmean, stdev
from typing import TYPE_CHECKING, NamedTuple

from ai.training.readings.choose import MODES, PAIRS, best, compare_mass, sizes
from ai.training.readings.corpus import LINKS, OUT, RADIUS
from ai.training.readings.sample import Ref, reserve

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.readings.choose import Scores

INDEX = {tuple(sorted((i, j))): n for n, (i, j) in enumerate(PAIRS)}


class Key(NamedTuple):
    """An answer, the original positions and the held source observations."""

    answer: int
    refs: tuple[Ref, ...]
    words: tuple[tuple[str, ...], ...]
    frequency: int

    @property
    def word(self) -> str:
        """The shared case-sensitive focal spelling."""
        return self.words[0][RADIUS]


def keys(root: Path, prefix: str) -> Iterator[Key]:
    """Verify that source articles, spellings and pairings have the expected form."""
    used: set[int] = set()
    spellings: set[str] = set()
    with (
        (root / f"{prefix}.keys").open(encoding="ascii") as answers,
        (root / f"{prefix}.text").open(encoding="utf-8") as text,
        (root / f"{prefix}.views").open(encoding="ascii") as tokens,
    ):
        n = int(next(tokens))
        count = 0
        for group in batched(answers, 4):
            rows = []
            obs = []
            for s in group:
                page, row, start, length, target = map(int, s.split())
                if page in used:
                    raise ValueError("Source reused")
                used.add(page)
                obs.append(Ref(page, row, start, length, target))
                rows.append(tuple(next(text).split()))
            if len(rows) != 4 or len({x[RADIUS] for x in rows}) != 1:
                raise ValueError("Spelling changed")
            words = tuple(rows)
            w = words[0][RADIUS].casefold()
            if w in spellings:
                raise ValueError("Folded Mass reused")
            spellings.add(w)
            freq = [[int(next(tokens).split()[1]) for _ in row] for row in rows]
            destinations = [x.label for x in obs]
            if sorted(Counter(destinations).values()) != [2, 2]:
                raise ValueError("Expected two pairs of exact destinations")
            count += 1
            yield Key(
                destinations.index(destinations[0], 1) - 1,
                tuple(obs),
                words,
                freq[0][RADIUS],
            )
        if count != n or next(tokens, None) or next(text, None):
            raise ValueError("Missing or surplus observations")


class Result(NamedTuple):
    """Give uniform credit to ties and count each spelling once."""

    assignment: float
    tied: bool
    triple: float


def credit(answer: int, scores: Scores) -> Result:
    """Judge both joint pairing and eight directed relative comparisons."""
    mask = best(scores)
    correct = (1 << answer) & mask
    partial = 0.0
    for i in range(4):
        true = i ^ (answer + 1)
        pos = scores[INDEX[(min(i, true), max(i, true))]]
        for k in range(4):
            if k not in {i, true}:
                neg = scores[INDEX[(min(i, k), max(i, k))]]
                partial += 1 if pos > neg else 0.5 if pos == neg else 0
    return Result(
        1 / mask.bit_count() if correct else 0.0, mask.bit_count() > 1, partial / 8
    )


def no_overlap(k: Key, radius: int) -> bool:
    """Require all literal slots across different uses to be disjoint, including marks."""
    windows = [
        {d: line[RADIUS + d].casefold() for d in range(-radius, radius + 1) if d}
        for line in k.words
    ]
    return not any(compare_mass(windows))


def distinct(k: Key) -> bool:
    """Reject source pairs matching at least six of the twelve visible slots."""
    folded = [[x.casefold() for x in line] for line in k.words]
    return all(
        sum(x == y for x, y in zip(folded[i], folded[j], strict=True)) < RADIUS + 1
        for i, j in PAIRS
    )


def diagnostics(k: Key) -> dict[str, Result]:
    """Audit for source structure and ordering shortcuts. Never use them to predict."""
    results = {
        f"order{i}": credit(
            k.answer, tuple(Fraction(int(a ^ b == i + 1)) for a, b in PAIRS)
        )
        for i in range(3)
    }
    for field in ("page", "row", "slot", "length"):
        results[field] = credit(
            k.answer, sizes([int(getattr(x, field)) for x in k.refs])
        )
    return results


class Case(NamedTuple):
    """Store one quartet with the two masked views evaluated in parallel."""

    cohort: str
    method: dict[str, Result]
    subsets: frozenset[str]


def subgroups(
    key: Key, metadata: list[str], view: str, *, unique: bool, repeated: bool
) -> frozenset[str]:
    """Keep all panels in the denominator and show predeclared restrictions."""
    groups = {"all"}
    common, supply, copy7, copy13 = map(int, metadata)
    clean = not common and supply == 15
    if clean:
        groups.add("disjoint")
    if view != "both":
        return frozenset(groups)
    flags = {
        "new13": not copy13,
        "new7": not copy7,
        "unrepeated": not repeated,
        "no_repeat": not common,
        "four": supply == 15,
        "adjacent1": no_overlap(key, 1),
        "adjacent2": no_overlap(key, 2),
    }
    groups.update(name for name, keep in flags.items() if keep)
    if clean:
        if not copy7:
            groups.add("clear")
            if not repeated and distinct(key):
                groups.add("strict")
        if unique:
            groups.add("unique")
        if flags["adjacent1"]:
            groups.add("inner1")
        if flags["adjacent2"]:
            groups.add("inner2")
        groups.add("lower" if key.word.islower() else "capital")
        groups.add(
            "few"
            if key.frequency < 10000
            else "many"
            if key.frequency >= 100000
            else "middle"
        )
    return frozenset(groups)


def read(root: Path, prefix: str, *, repeats: set[int]) -> Iterator[Case]:
    """Check that the six saved pairwise comparisons imply the saved choice."""
    seen: set[int] = set()
    with (root / f"{prefix}.choices").open(encoding="ascii") as choices:
        for number, key in enumerate(keys(root, prefix)):
            cohort = "B" if reserve(key.word) else "A"
            pages = {u.label for u in key.refs} | {u.page for u in key.refs}
            fresh = len(pages) == 6 and seen.isdisjoint(pages)
            if fresh:
                seen.update(pages)
            repeated = any(u.row in repeats for u in key.refs)
            for view in MODES:
                i, v, *flags, n = next(choices).split()
                if int(i) != number or v != view:
                    raise ValueError("Unexpected ordering")
                results = diagnostics(key)
                for _ in range(int(n)):
                    method, mask, *values = next(choices).split()
                    scores = tuple(map(Fraction, values))
                    if int(mask) != best(scores):
                        raise ValueError("Choice mismatch")
                    results[method] = credit(key.answer, scores)
                groups = subgroups(key, flags, view, unique=fresh, repeated=repeated)
                yield Case(
                    cohort, {view + "." + m: s for m, s in results.items()}, groups
                )
        if next(choices, None):
            raise ValueError("Surplus predictions")


def estimate(values: Iterable[float]) -> str:
    """Return percentages with descriptive spelling-level 1.96 standard-error bounds."""
    rows = list(values)
    mean = fmean(rows)
    width = 1.96 * stdev(rows) / sqrt(len(rows)) if len(rows) > 1 else float("nan")
    return "\t".join(f"{100 * x:.4f}" for x in (mean, mean - width, mean + width))


CONTRASTS = (
    ("near", "chance"),
    ("near", "words"),
    ("near", "near_size"),
    ("near", "expected"),
    ("near", "next_site"),
    ("near", "distant_site"),
    ("near", "near_count"),
    ("near", "frequency"),
    ("near", "bands"),
    ("first", "near"),
    ("fresh", "near"),
    ("side", "opposite"),
    ("exact", "mirror"),
    ("near", "side"),
    ("near", "exact"),
    ("shared", "near"),
    ("near", "other"),
    ("exact", "other_exact"),
    ("near", "paragraph"),
    ("near", "paragraph_w"),
    ("paragraph_w", "paragraph"),
    ("article_w", "article"),
    ("paragraph_w", "article_w"),
    ("middle", "shifted"),
    ("other", "paragraph"),
    ("near", "left.near"),
    ("near", "hole.near"),
)


def panel(cases: list[Case], name: str, view: str, subset: str) -> Iterator[str]:
    """Emit paired differences as well as absolute scores."""
    rows = [c.method for c in cases if subset in c.subsets]
    if not rows:
        return
    methods = [k for k in rows[0] if k.startswith(view + ".")]
    for full in methods:
        method = full.split(".")[1]
        results = [r[full] for r in rows]
        yield "\t".join(
            (
                name,
                view,
                subset,
                method,
                str(len(rows)),
                estimate(z.assignment for z in results),
                f"{100 * fmean(z.tied for z in results):.4f}",
                estimate(z.triple for z in results),
            )
        )
    for first, second in CONTRASTS:
        if "." in second and view != "both":
            continue
        x = view + "." + first
        y = second if "." in second else view + "." + second
        if x not in rows[0] or (y not in rows[0] and second != "chance"):
            continue
        base = Result(assignment=1 / 3, tied=True, triple=0.5)
        pairs = [(r[x], r.get(y, base)) for r in rows]
        yield "\t".join(
            (
                name,
                view,
                subset,
                first + "-" + second,
                str(len(rows)),
                estimate(a.assignment - b.assignment for a, b in pairs),
                "-",
                estimate(a.triple - b.triple for a, b in pairs),
            )
        )


def summarize(root: Path, prefix: str) -> None:
    """Save cohorts separately. Masked comparisons share the same spellings."""
    split = prefix.split(".", maxsplit=1)[0]
    with (LINKS / f"{split}.repeats.tsv").open(encoding="ascii") as f:
        repeats = {int(line.split()[0]) for line in f}
    cases = list(batched(read(root, prefix, repeats=repeats), len(MODES)))
    groups = ("all", "A", "B") if any(c[0].cohort == "B" for c in cases) else ("all",)
    with (root / f"{prefix}.report").open("w", encoding="ascii") as dest:
        print(
            "cohort\tview\tset\trule\tn\tassignment\tlow\thigh\ttied\ttriple\tlow3\thigh3",
            file=dest,
        )
        for group in groups:
            for i, view in enumerate(MODES):
                selected = []
                for row in cases:
                    c = row[i]
                    if group not in {"all", c.cohort}:
                        continue
                    if not i:
                        c = c._replace(
                            method={k: v for obs in row for k, v in obs.method.items()}
                        )
                    selected.append(c)
                for subset in sorted({s for c in selected for s in c.subsets}):
                    for line in panel(selected, group, view, subset):
                        print(line, file=dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    summarize(OUT, f"{args.split}.{args.seed}")
