"""Use every observed alphabetic word as a request to the construction engines."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.construction.engine import Evidence
from ai.training.construction.interval import Intervals

from .data import PANELS, SOURCE, WORK, divide, lines, windows
from .score import RESULTS, save

if TYPE_CHECKING:
    from .data import Line, Rows
    from .score import Values


def write(training: Rows) -> list[tuple[str, str, int, Line]]:
    """Supply a uniform end marker. Folio information never enters the engine."""
    data = Evidence((f"eva/{i}", (*r, ".")) for i, r in enumerate(training))
    intervals = Intervals(data)
    proposals = []
    for request in sorted({w for r in training for w in r if w.isalpha()}):
        for constructor in (data, intervals):
            ties: set[str] = set()
            for method, pick in constructor.choices((request,), ties).items():
                if request not in pick.words or not data.fresh(pick.words):
                    raise ValueError("Lost request or copied text")
                proposals.append((request, method, int(method in ties), pick.words))
    return proposals


def evaluate(job: tuple[Path, Path, str]) -> list[Values]:
    """Report exact complete lines and new subintervals of the same lines separately."""
    source, work, panel = job
    a, b = divide(source, panel)
    training = lines(a)
    outputs = write(training)
    save(
        work / f"requests-{panel}.tsv",
        "prompt method tie output",
        ((x, m, t, " ".join(y)) for x, m, t, y in outputs),
    )
    return summarize(panel, training, lines(b), outputs)


def summarize(
    panel: str, training: Rows, held: Rows, outputs: list[tuple[str, str, int, Line]]
) -> list[Values]:
    """Count a distinct output only once, including when several prompts agree."""
    requests = len({w for r in training for w in r if w.isalpha()})
    predictions: dict[str, set[Line]] = defaultdict(set)
    totals: Counter[str] = Counter()
    ties: Counter[str] = Counter()
    for _, m, t, r in outputs:
        totals[m] += 1
        ties[m] += t
        predictions[m].add(r)
    result: list[Values] = []
    for k in (0, 3, 4, 5):

        def parts(rows: Rows, k: int = k) -> set[Line]:
            return {
                part
                for row in rows
                for part in (windows(row, k) if k else [row])
                if k or len(part) >= 5
            }

        old = parts(training)
        targets = parts(held) - old
        for key, ps in sorted(predictions.items()):
            units = parts(sorted(ps)) - old
            result.append(
                (
                    panel,
                    key,
                    k,
                    requests,
                    totals[key],
                    ties[key],
                    len(ps),
                    len(units),
                    len(targets),
                    len(units & targets),
                )
            )
    return result


def main() -> None:
    """Run unchanged choices for single-word inputs in all panels."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--out", type=Path, default=RESULTS)
    parser.add_argument("--work", type=Path, default=WORK)
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    args.work.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=get_context("spawn")
    ) as pool:
        groups = list(pool.map(evaluate, [(args.source, args.work, p) for p in PANELS]))
    save(
        args.out / "existing-construction.tsv",
        "panel method window requests answered ties distinct offers targets hits",
        (r for g in groups for r in g),
    )


if __name__ == "__main__":
    main()
