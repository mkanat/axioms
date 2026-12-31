"""Try reciprocal placements and whole-page alternatives with unchanged proposals."""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from typing import TYPE_CHECKING

from ai.training.simple.mobility.corroborate import (
    HERE,
    assignments,
    measures,
    spelling,
)
from ai.training.simple.mobility.positions import entries
from ai.training.simple.mobility.strong import select
from ai.training.simple.mobility.train import OUT, freeze

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.simple.mobility.corroborate import Key, Table
    from ai.training.simple.mobility.positions import Entry

PREFER = HERE / "prefer"
KEYS = (
    "proper",
    "forward",
    "near_back",
    "near_turned",
    "near_fresh",
    "near_fresh_turned",
    "far_fresh",
    "near_forward",
)


def evidence(c: dict[str, int], name: str, *, relative: bool) -> Fraction:
    """Support among distinct whole articles or distinct independent frames."""
    n = c[name]
    if not relative:
        return Fraction(n)
    if name in {"proper", "forward"}:
        denom = c["x_en"] + c["y_simple"]
    elif name == "near_forward":
        denom = c["near_x_en"] + c["near_y_simple"]
    else:
        side = name.partition("_")[0]
        denom = c[f"{side}_x_simple"] + c[f"{side}_y_en"]
    return Fraction(n, denom or 1)


def ranking(values: list[Fraction]) -> list[int]:
    """Keep only the order including exact equality, as required by the selector."""
    strength = {v: i for i, v in enumerate(sorted(set(values)))}
    return [strength[v] for v in values]


def variants(lexicon: list[Entry], counts: Table) -> Iterator[tuple[str, set[int]]]:
    """Select literal or relative reciprocal maxima and count-only cuts."""
    data = [counts[spelling(e)] for e in lexicon]
    for name in KEYS:
        twice = {i for i, c in enumerate(data) if c[name] >= 2}
        if name.startswith(("near_", "far_")):
            yield name + "-two", twice
        for relative in (False, True):
            values = ranking([evidence(c, name, relative=relative) for c in data])
            for strict in (True, False):
                keep = select(lexicon, values, strict=strict)
                label = (
                    name
                    + ("-share" if relative else "-count")
                    + ("-strict" if strict else "-ties")
                )
                yield label, keep & twice


def challenge(counts: Table, observed: set[Key]) -> None:
    """Compare assignments using only pages or placements."""
    tally: Counter[tuple[str, str, int]] = Counter()
    accidental: Counter[str] = Counter()
    for r in assignments(HERE / "rivals.tsv"):
        accidental[r.kind] += sum(key in observed for key in r.switches())
        for name in KEYS:
            for relative in (False, True):
                scores = [
                    evidence(counts[k], name, relative=relative)
                    for k in (r.a, r.b, *r.switches())
                ]
                delta = scores[0] + scores[1] - scores[2] - scores[3]
                label = name + ("-share" if relative else "-count")
                tally[(r.kind, label, (delta > 0) - (delta < 0))] += 1
    print("Published alternatives recovered", dict(accidental))
    with (PREFER / "comparisons.txt").open("w", encoding="utf-8") as out:
        print(
            "assignment\tmetric\tpreferred\ttied\treversed\tswitched_links_in_table",
            file=out,
        )
        for kind, label in sorted({(k, m) for k, m, _ in tally}):
            print(
                kind,
                label,
                *(tally[(kind, label, i)] for i in (1, 0, -1)),
                accidental[kind],
                sep="\t",
                file=out,
            )


def main() -> None:
    """Commit every retained table and comparison before reading independent labels."""
    PREFER.mkdir(exist_ok=True)
    actual = measures(HERE / "paired.tsv")
    lexicon = entries(OUT / "exchanges.tsv")
    files = []
    for name, keep in variants(lexicon, actual):
        path = PREFER / f"{name}.tsv"
        with path.open("w", encoding="utf-8") as out:
            for i in sorted(keep):
                e = lexicon[i]
                print(*spelling(e), e.round, e.support, sep="\t", file=out)
        files.append(path)
        print(
            name, len(keep), dict(Counter(lexicon[i].round for i in keep)), flush=True
        )
    challenge(actual | measures(HERE / "switched.tsv"), set(actual))
    freeze(PREFER, [*files, PREFER / "comparisons.txt"])


if __name__ == "__main__":
    main()
