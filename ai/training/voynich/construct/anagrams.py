"""Let positions between Masses choose between spellings using letters.run."""

from __future__ import annotations

import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.letters import run

from .data import PANELS, SOURCE, divide, lines
from .score import RESULTS, save

if TYPE_CHECKING:
    from .data import Rows
    from .score import Values


def measure(training: Rows, held: Rows) -> list[Values]:
    """Give every word as an unordered inventory of letters, in its original slot."""
    evidence = run.Evidence(training)
    totals: run.Totals = defaultdict(lambda: defaultdict(float))
    for row in held:
        complete = dict.fromkeys(run.WORD_RULES, 1.0)
        ambiguous = False
        for i, options, winners in evidence.construct(run.scramble(row)):
            target = row[i : i + len(options)]
            if len(options[0]) > 1:
                ambiguous = True
                run.report_words(totals, evidence.counts, options, winners, target)
            for method, tied in winners.items():
                complete[method] *= (target in tied) / len(tied)
        known = all(w in evidence.counts for w in row)
        groups = ["all-lines", "known-lines" if known else "novel-word-lines"]
        if ambiguous:
            groups.extend(
                ("ambiguous-lines", "ambiguous-known" if known else "ambiguous-novel")
            )
        for group in groups:
            bucket = totals[group]
            bucket["N"] += 1
            for k, v in complete.items():
                bucket[k] += v
    return [
        (group, int(t["N"]), *(f"{t[m]:.8f}" for m in run.WORD_RULES))
        for group, t in sorted(totals.items())
    ]


def evaluate(job: tuple[Path, str]) -> list[Values]:
    """Keep original per-slot and consecutive-run rules, including abstentions."""
    source, panel = job
    a, b = divide(source, panel)
    return [(panel, *r) for r in measure(lines(a), lines(b))]


def main() -> None:
    """Reproduce the letter-bag experiments."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--out", type=Path, default=RESULTS)
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=get_context("spawn")
    ) as pool:
        groups = list(pool.map(evaluate, [(args.source, p) for p in PANELS]))
    save(
        args.out / "existing-anagrams.tsv",
        "panel group cases mass separate joint reversed",
        (r for g in groups for r in g),
    )


if __name__ == "__main__":
    main()
