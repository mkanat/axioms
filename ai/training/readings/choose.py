"""Compare every pairing of four positions without consulting its references."""

from __future__ import annotations

import argparse
import subprocess
from contextlib import nullcontext
from fractions import Fraction
from itertools import combinations
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.index import shards
from ai.training.readings.corpus import OUT, RADIUS
from ai.training.readings.records import compile_program

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence
    from pathlib import Path

MODES = ("both", "left", "hole")
PAIRS = tuple(combinations(range(4), 2))
METHODS = (
    "exact",
    "mirror",
    "side",
    "opposite",
    "near",
    "rare",
    "alphabetic",
    "shared",
    "literal",
    "same_offset",
    "far",
    "alone",
    "two",
    "first",
    "fresh",
)
type Scores = tuple[Fraction, ...]


class Evidence(NamedTuple):
    """Set counts from aligning each use on the spelling at zero."""

    shared: int
    nonempty: int
    match7: int
    match13: int
    counts: dict[str, tuple[int, ...]]
    turns: tuple[int, ...]


class Context(NamedTuple):
    """Only visible positions with their original signed coordinates."""

    words: dict[int, str]
    frequencies: dict[int, int]
    surface: dict[int, str]
    center: str


def visible(view: str, d: int) -> bool:
    """Hide the center itself and any withheld positions."""
    if view not in MODES:
        raise ValueError(view)
    return d != 0 and (view != "left" or d < 0) and (view != "hole" or d != 1)


def read(root: Path, prefix: str) -> Iterator[tuple[str, list[Context], Evidence]]:
    """Keep the folds of each window together in a fixed order."""
    with (
        (root / f"{prefix}.views").open(encoding="ascii") as ids,
        (root / f"{prefix}.text").open(encoding="utf-8") as text,
        (root / f"{prefix}.support").open(encoding="ascii") as support,
    ):
        size = int(next(ids))
        for _ in range(size):
            lines = [next(text).split() for _ in range(4)]
            freq = [[int(next(ids).split()[1]) for _ in row] for row in lines]
            for view in MODES:
                uses = []
                for line, f in zip(lines, freq, strict=True):
                    which = tuple(
                        i for i in range(len(line)) if visible(view, i - RADIUS)
                    )
                    uses.append(
                        Context(
                            {i - RADIUS: line[i].casefold() for i in which},
                            {i - RADIUS: f[i] for i in which},
                            {i - RADIUS: line[i] for i in which},
                            line[RADIUS].casefold(),
                        )
                    )
                flags = tuple(map(int, next(support).split()))
                counts = {}
                for name in METHODS:
                    got, *values = next(support).split()
                    if name != got or len(values) != 16:
                        raise ValueError("Unexpected set counts")
                    counts[name] = tuple(map(int, values))
                yield (
                    view,
                    uses,
                    Evidence(flags[0], flags[1], flags[2], flags[3], counts, flags[4:]),
                )
        if next(ids, None) or next(text, None) or next(support, None):
            raise ValueError("Surplus observations")


def ratio(numerator: int, denominator: int) -> Fraction:
    """Use no evidence when neither position has a witness."""
    return Fraction(numerator, denominator) if denominator else Fraction(0)


def sizes(values: Sequence[int]) -> Scores:
    """Compare the largest possible overlaps from sizes alone."""
    return tuple(
        ratio(min(values[a], values[b]), max(values[a], values[b])) for a, b in PAIRS
    )


def totals(hist: tuple[int, ...]) -> tuple[list[int], list[int]]:
    """Marginal uses and joint uses are different observations."""
    ring = [sum(n for k, n in enumerate(hist) if (k >> i) & 1) for i in range(4)]
    joint = [
        sum(n for k, n in enumerate(hist) if (k >> a) & 1 and (k >> b) & 1)
        for a, b in PAIRS
    ]
    return ring, joint


def place(hist: tuple[int, ...]) -> Scores:
    """Compare the sets of earlier occurrences retained by each use."""
    return overlap(*totals(hist))


def overlap(ring: list[int], joint: list[int]) -> Scores:
    """Count the fraction of places observed for either use that support both."""
    if not all(
        0 <= v <= min(ring[a], ring[b]) for v, (a, b) in zip(joint, PAIRS, strict=True)
    ):
        raise ValueError("Invalid intersection counts")
    return tuple(
        ratio(n, ring[i] + ring[j] - n) for n, (i, j) in zip(joint, PAIRS, strict=True)
    )


def inventory(uses: list[Context]) -> list[dict[int, str]]:
    """Keep alphabetic cues from the same frequency interval as the position scans."""
    return [
        {
            d: s
            for d, s in u.words.items()
            if s != u.center and s.isalpha() and 0 < u.frequencies[d] <= 1000000
        }
        for u in uses
    ]


def compare_mass(positions: list[dict[int, str]]) -> Scores:
    """Count the common visible Masses between uses, ignoring displacement."""
    bags = [set(line.values()) for line in positions]
    return tuple(Fraction(len(bags[a] & bags[b])) for a, b in PAIRS)


def compare_offsets(positions: list[dict[int, str]]) -> Scores:
    """Count equal Masses at identical offsets."""
    return tuple(
        Fraction(sum(x == positions[j][d] for d, x in positions[i].items()))
        for i, j in PAIRS
    )


def controls(uses: list[Context]) -> dict[str, Scores]:
    """Direct matching, form alone and the sizes of available cue inventories."""
    cues = inventory(uses)
    words = [u.words for u in uses]
    surface = [u.surface for u in uses]
    bands = [{d: str(f.bit_length()) for d, f in u.frequencies.items()} for u in uses]
    shape = [
        {d: ("L" if x.isalpha() else "N" if x.isnumeric() else x) for d, x in p.items()}
        for p in words
    ]
    return {
        "case": compare_mass(surface),
        "words": compare_mass(words),
        "signed": compare_offsets(words),
        "adjacent": compare_offsets(
            [{d: s for d, s in w.items() if abs(d) == 1} for w in words]
        ),
        "form": compare_offsets(shape),
        "bands": compare_offsets(bands),
        "cue": compare_mass(cues),
        "slots": sizes([len(c) for c in cues]),
        "frequency": sizes(
            [sum(u.frequencies[d] for d in c) for u, c in zip(uses, cues, strict=True)]
        ),
    }


def comparisons(uses: list[Context], e: Evidence) -> dict[str, Scores]:
    """Build literal, positional and exposure-only pair comparisons."""
    scores = controls(uses)
    if e.shared != int(any(scores["cue"])):
        raise ValueError("Direct cue comparison disagrees with alignment")
    for name, h in e.counts.items():
        scores[name] = place(h)
        if name in {"exact", "near", "side"}:
            marginal, joint = totals(h)
            scores[name + "_size"] = sizes(marginal)
            scores[name + "_count"] = tuple(map(Fraction, joint))
    n = sum(e.counts["near"])
    ring, _ = totals(e.counts["near"])
    scores["expected"] = overlap(
        [c * n for c in ring], [ring[a] * ring[b] for a, b in PAIRS]
    )
    doubled = [2 * c for c in ring]
    scores["next_site"] = overlap(doubled, list(e.turns[:6]))
    scores["distant_site"] = overlap(doubled, list(e.turns[6:]))
    return scores


def wider(lines: Iterator[str], e: Evidence) -> dict[str, Scores]:
    """Use identical cues around other Masses and in larger components."""
    scores = {}
    for name in (
        "other",
        "other_exact",
        "paragraph",
        "paragraph_w",
        "middle",
        "shifted",
        "article",
        "article_w",
    ):
        values = list(map(int, next(lines).split()))
        if name in {"other", "other_exact"}:
            ring, joint = totals(e.counts["near" if name == "other" else "exact"])
            values = [n - w for n, w in zip(values, ring + joint, strict=True)]
        scores[name] = overlap(values[:4], values[4:])
        scores[name + "_size"] = sizes(values[:4])
    return scores


def best(scores: Scores) -> int:
    """Encode all best pairings in three bits. No tie depends on input order."""
    if len(scores) != 6:
        raise ValueError("Expected six pairs")
    choices = [scores[i] + scores[5 - i] for i in range(3)]
    winner = max(choices)
    return sum(1 << i for i, score in enumerate(choices) if score == winner)


def closest(scores: Scores, u: int) -> int:
    """Pick any strongest companion without constraining the other two uses."""
    neighboring = [
        (a ^ b, s) for (a, b), s in zip(PAIRS, scores, strict=True) if u in {a, b}
    ]
    high = max(s for _, s in neighboring)
    return sum(1 << (k - 1) for k, s in neighboring if s == high)


def predict(root: Path, prefix: str, *, other: bool = False) -> None:
    """Save unscored six pair comparisons, with no answer information."""
    with (
        (root / f"{prefix}.choices").open("w", encoding="ascii") as dest,
        (root / f"{prefix}.partners").open("w", encoding="ascii") as peers,
        (
            (root / f"{prefix}.other").open(encoding="ascii")
            if other
            else nullcontext()
        ) as extra,
    ):
        for i, (view, uses, e) in enumerate(read(root, prefix)):
            scores = comparisons(uses, e)
            if extra is not None and view == "both":
                scores.update(wider(extra, e))
            print(
                i // 3,
                view,
                e.shared,
                e.nonempty,
                e.match7,
                e.match13,
                len(scores),
                file=dest,
            )
            for name, row in scores.items():
                print(name, best(row), *row, file=dest)
            if view != "both":
                print(
                    i // 3,
                    view,
                    e.shared,
                    e.nonempty,
                    *(best(scores[name]) for name in ("near", "words", "shared")),
                    *(closest(scores["shared"], u) for u in range(4)),
                    file=peers,
                )
        if extra is not None and next(extra, None):
            raise ValueError("Surplus wider observations")


def run(prefix: str, *, other: bool) -> None:
    """Count observations and write blind choices."""
    exe = compile_program("compare")
    parts = shards()
    subprocess.run([exe, OUT / prefix, str(len(parts))], check=True)
    if other:
        exe = compile_program("other")
        subprocess.run([exe, OUT, prefix, *(p.directory for p in parts)], check=True)
    predict(OUT, prefix, other=other)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument(
        "--other", action="store_true", help="Also scan positions away from W"
    )
    args = parser.parse_args()
    run(f"{args.split}.{args.seed}", other=args.other)
