"""Separate lack of witnesses for a continuation from the choice among them."""

from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from itertools import pairwise
from multiprocessing import get_context
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.continuation.matrix import END, Matrix
from ai.training.continuation.run import WIDTH, reachable

from .data import MAIN, PANELS, SOURCE, divide, lines
from .english import samples
from .scale import english
from .score import RESULTS, save

if TYPE_CHECKING:
    from .data import Line, Rows
    from .score import Values

FIELDS = "cases common known_next contact_next tail_copy frame_copy vocabulary adjacency offsets separate shared pair novel_pair"


def limits(m: Matrix, last: str, tail: Line) -> Counter[str]:
    """Apply the walk's exact witness requirements, including to seen endings."""
    chain = (last, *tail)
    counts = Counter(
        cases=1,
        known_next=int(tail[0] in m.positions),
        contact_next=int(tail[0] in m.after.get(last, {})),
        tail_copy=int(m.seen_ending(tail)),
        frame_copy=int(m.seen_ending(chain)),
    )
    if any(w not in m.positions for w in chain):
        return counts
    counts["vocabulary"] = 1
    if any(b not in m.after[a] for a, b in pairwise((*chain, END))):
        return counts
    counts["adjacency"] = 1
    if any(d not in m.positions[w] for d, w in enumerate(reversed(chain))):
        return counts
    counts["offsets"] = 1
    ok = True
    for i, (a, b) in enumerate(pairwise(chain)):
        d = len(tail) - i
        rows = [r for r in m.positions[a][d] if r[-d] == b]
        if not rows:
            return counts
        if i == 0:
            counts["separate"] = 1
        elif not any(len(r) > d + 1 and r[-d - 2] == chain[i - 1] for r in rows):
            ok = False
    counts["shared"] = 1
    counts["pair"] = int(ok)
    counts["novel_pair"] = int(ok and not counts["tail_copy"])
    return counts


def measure(training: Rows, held: Rows) -> list[Values]:
    """Include abstentions, every ended suffix and all ties on the common word."""
    m = Matrix(training)
    words = Counter(w for row in training for w in row)
    max_count = max(words.values())
    top = {w for w, n in words.items() if n == max_count}
    totals: dict[str, Counter[str]] = {"single": Counter(), "multiple": Counter()}
    for row in held:
        if len(row) <= WIDTH:
            continue
        last, tail = row[WIDTH - 1], row[WIDTH:]
        c = limits(m, last, tail)
        if c["frame_copy"] > c["pair"]:
            raise ValueError("Missing a witnessed ending")
        if (
            last in m.positions
            and any(w.isalpha() for w in tail)
            and not c["tail_copy"]
        ):
            check = reachable(m, last, tail)
            if any(
                check[k] != c[k]
                for k in (
                    "vocabulary",
                    "adjacency",
                    "offsets",
                    "separate",
                    "shared",
                    "pair",
                )
            ):
                raise ValueError("Continuation checks disagree")
        c["common"] = int(tail[0] in top)
        totals["single" if len(tail) == 1 else "multiple"].update(c)
    return [
        (
            key,
            *(
                f"{c[k] / len(top):.9f}" if k == "common" else c[k]
                for k in FIELDS.split()
            ),
        )
        for key, c in totals.items()
    ]


def evaluate(job: tuple[int, str, bool]) -> list[Values]:
    """Use all Voynich panels and both sizes of the matched English controls."""
    i, panel, pooled = job
    if i < 0:
        a, b = divide(SOURCE, panel)
        train, held = lines(a), lines(b)
    else:
        train, held = english(i, panel, pooled=pooled)
    name = "eva" if i < 0 else f"brown{i}"
    return [
        (name, panel, "pooled" if pooled else "matched", *v)
        for v in measure(train, held)
    ]


def main() -> None:
    """Compare the same nonempty continuations as in the original test."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--out", type=Path, default=RESULTS)
    args = parser.parse_args()
    jobs = [(-1, panel, False) for panel in PANELS]
    jobs.extend(
        (i, p, pooled)
        for i in samples.SAMPLES
        for p in MAIN
        for pooled in (False, True)
    )
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=get_context("spawn")
    ) as pool:
        blocks = list(pool.map(evaluate, jobs))
    save(
        args.out / "tails.tsv",
        "sample panel size group " + FIELDS,
        (r for b in blocks for r in b),
    )


if __name__ == "__main__":
    main()
