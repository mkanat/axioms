"""Test whether re-aligning inferred partners helps write the next Mass."""

from __future__ import annotations

import argparse
import subprocess
from collections import Counter, defaultdict
from itertools import repeat
from statistics import fmean
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.index import shards
from ai.training.readings.choose import MODES
from ai.training.readings.corpus import OUT, RADIUS
from ai.training.readings.records import compile_program
from ai.training.readings.sample import reserve
from ai.training.readings.score import estimate, keys

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

SINGLE = ("pool", "solo", "run", "focused")
PAIRED = {
    "joint": "solo",
    "reciprocal": "solo",
    "combined": "focused",
    "tied": "focused",
}
type Lists = dict[tuple[str, int], tuple[int, ...]]


class Hit(NamedTuple):
    """Top-one and top-ten hits and whether a proposal changed."""

    one: float
    ten: float
    changed: float


def predictions(lines: Iterator[str], q: int, v: str, u: int) -> Lists:
    """Read proposed Masses for this use, including every possible partner."""
    result = {}
    for plan in (*SINGLE, *PAIRED):
        for other in range(4) if plan in PAIRED else (-1,):
            if other == u:
                continue
            i, view, which, kind, j, *ids = next(lines).split()
            if (int(i), view, int(which), kind, int(j)) != (q, v, u, plan, other):
                raise ValueError("Unexpected prediction")
            result[(plan, other)] = tuple(map(int, ids))
    return result


def average(values: list[Hit]) -> Hit:
    """Give equal weight to tied assignments or within-word positions."""
    return Hit(
        fmean(v.one for v in values),
        fmean(v.ten for v in values),
        fmean(v.changed for v in values),
    )


def hits(
    u: int, answers: list[int], ranks: Lists, masks: dict[str, int]
) -> dict[str, Hit]:
    """Judge all proposed lists. Compare partner methods with their solo versions."""
    result = {}
    w = answers[u]
    for method in SINGLE:
        z = ranks[(method, -1)]
        result[method] = Hit(float(w in z[:1]), float(w in z), 0.0)
    for name, mask in masks.items():
        chosen = [u ^ (p + 1) for p in range(3) if (1 << p) & mask]
        for method, back in PAIRED.items():
            base = ranks[(back, -1)][:1]
            proposals = [ranks[(method, j)] for j in chosen]
            result[f"{method}.{name}"] = average(
                [
                    Hit(float(w in z[:1]), float(w in z), float(z[:1] != base))
                    for z in proposals
                ]
            )
        # An evaluation diagnostic only. No held Mass can enter a proposal.
        rate = fmean(w == answers[j] for j in chosen)
        result[f"agree.{name}"] = Hit(rate, rate, 0.0)
    return result


class Panel(NamedTuple):
    """One complete spelling in one view, scored before reporting any subset."""

    cohort: str
    view: str
    disjoint: bool
    letters: list[bool]
    results: list[dict[str, Hit]]


def panels(root: Path, prefix: str, *, linked: bool) -> Iterator[Panel]:
    """Open the held +1s and references only to score previously saved choices."""
    with (
        (root / f"{prefix}.partners").open(encoding="ascii") as decisions,
        (root / f"{prefix}.next").open(encoding="ascii") as written,
        (root / f"{prefix}.views").open(encoding="ascii") as views,
        (root / f"{prefix}.text").open(encoding="utf8") as raw,
    ):
        n = int(next(views))
        truth = keys(root, prefix) if linked else repeat(None, n)
        for q, key in zip(range(n), truth, strict=True):
            words = [next(raw).split() for _ in range(4)]
            cohort = "B" if reserve(words[0][RADIUS]) else "A"
            hidden = [
                [int(next(views).split()[0]) for _ in row][RADIUS + 1] for row in words
            ]
            letters = [row[RADIUS + 1].isalpha() for row in words]
            for view in MODES[1:]:
                i, v, common, supply, near, words_mask, shared, *direct = next(
                    decisions
                ).split()
                if (int(i), v) != (q, view):
                    raise ValueError("Unexpected choice")
                masks = {
                    "uniform": 7,
                    "near": int(near),
                    "words": int(words_mask),
                    "shared": int(shared),
                }
                if key is not None:
                    masks["true"] = 1 << key.answer
                    masks["wrong"] = 7 ^ masks["true"]
                yield Panel(
                    cohort,
                    view,
                    common == "0" and supply == "15",
                    letters,
                    [
                        hits(
                            u,
                            hidden,
                            predictions(written, q, view, u),
                            {**masks, "closest": int(direct[u])},
                        )
                        for u in range(4)
                    ],
                )
        if any(next(f, None) for f in (decisions, written, views, raw)):
            raise ValueError("Surplus observations")


def pairs(methods: dict[str, list[Hit]]) -> Iterator[tuple[str, str]]:
    """Contrast each reciprocal method with the corresponding standalone rule."""
    for name in methods:
        plan, _, selector = name.partition(".")
        if plan in PAIRED:
            yield name, PAIRED[plan]
        if selector in {"near", "shared", "true", "closest"}:
            yield name, plan + ".uniform"
            if selector == "true":
                yield name, plan + ".wrong"
    yield "focused", "run"
    yield "solo", "pool"
    yield "solo", "run"


def report(root: Path, prefix: str, *, linked: bool) -> None:
    """Average first within each spelling so all four positions count once together."""
    by: dict[tuple[str, ...], dict[str, list[Hit]]] = defaultdict(
        lambda: defaultdict[(str, list[Hit])](list)
    )
    n: Counter[tuple[str, ...]] = Counter()
    for p in panels(root, prefix, linked=linked):
        subsets = {
            "all": p.results,
            "letters": [
                r for r, alpha in zip(p.results, p.letters, strict=True) if alpha
            ],
        }
        if p.disjoint:
            subsets["disjoint"] = p.results
        for name in ("all", p.cohort) if prefix.startswith("test.") else ("all",):
            for subset, uses in subsets.items():
                if not uses:
                    continue
                group = name, p.view, subset
                n[group] += len(uses)
                for m in uses[0]:
                    by[group][m].append(average([h[m] for h in uses]))
    with (root / f"{prefix}.writing").open("w", encoding="ascii") as out:
        print(
            "cohort\tview\tset\trule\tn\tuses\tone\tlow\thigh\tten\tlow10\thigh10\tchanged",
            file=out,
        )
        for group, rules in sorted(by.items()):
            for name, values in rules.items():
                print(
                    *group,
                    name,
                    len(values),
                    n[group],
                    estimate(h.one for h in values),
                    estimate(h.ten for h in values),
                    f"{100 * fmean(h.changed for h in values):.4f}",
                    sep="\t",
                    file=out,
                )
            for a, b in pairs(rules):
                rows = list(zip(rules[a], rules[b], strict=True))
                print(
                    *group,
                    a + "-" + b,
                    len(rows),
                    n[group],
                    estimate(x.one - y.one for x, y in rows),
                    estimate(x.ten - y.ten for x, y in rows),
                    "-",
                    sep="\t",
                    file=out,
                )


def run(prefix: str, *, linked: bool) -> None:
    """Predict from the training records, then evaluate the sealed lists."""
    exe = compile_program("write")
    subprocess.run([exe, OUT / prefix, str(len(shards()))], check=True)
    report(OUT, prefix, linked=linked)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--prose", action="store_true")
    args = parser.parse_args()
    base = f"{args.split}.{args.seed}"
    run(base + ".prose" if args.prose else base, linked=not args.prose)
