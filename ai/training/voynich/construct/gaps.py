"""Compare the actual positions of spaces with rearranged lengths on identical text."""

from __future__ import annotations

import argparse
import subprocess
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from math import comb
from multiprocessing import get_context
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.wordspaces import run as spaces

from .data import WORK
from .score import RESULTS, save
from .uncertainty import inputs, jobs
from .units import cuts, load

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .data import Rows
    from .score import Values

type Weights = dict[int, Fraction]
type Guesses = dict[str, list[spaces.Row]]
FIELDS = "lines reference proposals matches permuted fixed above below equal above_fixed below_fixed equal_fixed"


def expected(lengths: tuple[int, ...], *, fixed: bool) -> Weights:
    """Give each position its probability of carrying a gap under all length orders."""
    if fixed and len(lengths) < 3:
        return {lengths[0]: Fraction(1)} if len(lengths) == 2 else {}
    offset = lengths[0] if fixed else 0
    widths = lengths[1:-1] if fixed else lengths
    n = len(widths)
    sums: list[Counter[int]] = [Counter() for _ in range(n + 1)]
    sums[0][offset] = 1
    for i, w in enumerate(widths):
        for j in range(i, -1, -1):
            for x, m in sums[j].items():
                sums[j + 1][x + w] += m
    weights: Weights = defaultdict(Fraction)
    for j in range(0 if fixed else 1, n + 1 if fixed else n):
        for x, m in sums[j].items():
            weights[x] += Fraction(m, comb(n, j))
    if sum(weights.values()) != max(0, len(lengths) - 1):
        raise ValueError("Lost a boundary in a length rearrangement")
    return weights


def infer(work: Path, source: Path, rows: list[spaces.Row]) -> Guesses:
    """Pass only the aligned letter streams to the existing wordspaces program."""
    result: Guesses = {}
    with TemporaryDirectory(dir=work) as folder:
        d = Path(folder)
        # One continuous stream per row also suppresses the optional prefix
        # questions that would otherwise use the reference word counts.
        spaces.prepare(source, [(b"".join(r),) for r in rows], d)
        for width, mode, methods in (
            (0, "normal", ("both", "contact")),
            (0, "shuffled", ("shuffled-start",)),
            (8, "normal", ("revised",)),
            (11, "normal", ("revised",)),
        ):
            subprocess.run(
                [str(work / "align"), folder, "10", str(width), mode],
                check=True,
                stdout=subprocess.DEVNULL,
            )
            for method in methods:
                result[f"{method}-{width}"] = load(d / method)[: len(rows)]
    return result


def project(held: Rows) -> list[spaces.Row]:
    """Apply the original engine's alphabet to the held lines."""
    return [
        tuple(w for x in row if (w := spaces.letters(x.encode("ascii"))))
        for row in held
    ]


def scores(
    rows: list[spaces.Row], clear: list[bool], guesses: Guesses
) -> Iterator[Values]:
    """Compare with and without the first and last lengths held fixed."""
    totals: dict[tuple[str, str], dict[str, Fraction]] = defaultdict(
        lambda: defaultdict(Fraction)
    )
    for i, (row, flag) in enumerate(zip(rows, clear, strict=True)):
        gold = cuts(row)
        lengths = tuple(map(len, row))
        free = expected(lengths, fixed=False)
        end = expected(lengths, fixed=True)
        for label, answers in guesses.items():
            y = answers[i]
            if b"".join(y) != b"".join(row):
                raise ValueError("The test letters changed")
            chosen = cuts(y)
            hits = len(chosen & gold)
            x = sum((free.get(k, Fraction()) for k in chosen), Fraction())
            z = sum((end.get(k, Fraction()) for k in chosen), Fraction())
            for group in ("all", "clear") if flag else ("all",):
                c = totals[(group, label)]
                c["lines"] += 1
                c["reference"] += len(gold)
                c["proposals"] += len(chosen)
                c["matches"] += hits
                c["permuted"] += x
                c["fixed"] += z
                for name, control in (("", x), ("_fixed", z)):
                    comparison = (
                        "above"
                        if hits > control
                        else "below"
                        if hits < control
                        else "equal"
                    )
                    c[comparison + name] += 1
    for key, c in sorted(totals.items()):
        yield (
            *key,
            *(
                f"{float(c[k]):.9f}" if k in {"permuted", "fixed"} else int(c[k])
                for k in FIELDS.split()
            ),
        )


def evaluate(job: tuple[int, str, Path]) -> list[Values]:
    """Rebuild an independent training inventory for each held group."""
    sample, panel, work = job
    train, held, clear = inputs(sample, panel)
    rows = project(held)
    name = "eva" if sample < 0 else f"brown{sample}"
    with TemporaryDirectory(dir=work) as d:
        source = Path(d) / "train"
        source.write_text("".join("".join(r) + "\n" for r in train), encoding="ascii")
        guesses = infer(work, source, rows)
    return [(name, panel, *r) for r in scores(rows, clear, guesses)]


def main() -> None:
    """Use the complete set of original and matched panels."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--out", type=Path, default=RESULTS)
    parser.add_argument("--work", type=Path, default=WORK / "gaps")
    args = parser.parse_args()
    args.work.mkdir(parents=True, exist_ok=True)
    spaces.build(args.work / "align")
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=get_context("spawn")
    ) as pool:
        blocks = list(pool.map(evaluate, [(i, p, args.work) for i, p in jobs()]))
    save(
        args.out / "gaps.tsv",
        "sample panel group rule " + FIELDS,
        (r for b in blocks for r in b),
    )


if __name__ == "__main__":
    main()
