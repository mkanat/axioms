"""Check the follow-up word and batch trials against independent solver paths."""

from __future__ import annotations

import os
import sys
from itertools import starmap
from pathlib import Path
from typing import TYPE_CHECKING, cast

from ai.inference.experiments.algorithms import cases
from ai.inference.experiments.algorithms.chains import Closure
from ai.inference.experiments.algorithms.ideals import Ideals
from ai.inference.experiments.algorithms.linear import Linear
from ai.inference.experiments.algorithms.matching import Matching
from ai.inference.experiments.algorithms.propagation.compare import design, read
from ai.inference.experiments.algorithms.selection import batch, reuse

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.benchmark import Model
    from ai.inference.experiments.algorithms.cases import Row

ROOT = Path(__file__).parent


def replay(words_path: Path) -> None:
    """Check the full masks outside the timer, including unfixed questions."""
    rows = cases.words(words_path)
    reference = Ideals(Closure(rows))
    suites = {"batch": batch.suites(rows), "reuse": reuse.suites(rows)}
    plan = {
        key: methods
        for key, methods in design(ROOT / "design.csv").items()
        if key[0] in suites
    }
    groups = read(Path(os.environ.get("INFERENCE_RESULTS", ROOT)), plan)
    total = 0
    for (experiment, suite), (_, blocks) in groups.items():
        make, _ = suites[experiment][suite]
        for block in blocks:
            run = next(iter(block.values()))
            case = make(run.seed)
            solver: Model
            if case.facts == rows:
                solver = reference
            elif suite in {"short", "sparse", "narrow"}:
                solver = Matching(Closure(cast("list[Row]", case.facts)))
            else:
                solver = Linear(case.facts)
            answers = starmap(solver.answer, case.questions)
            masks = "".join(str(sum(1 << (v + 1) for v in ans)) for ans in answers)
            if masks != run.masks:
                raise ValueError((experiment, suite, run.seed))
            total += len(masks)
    print(f"Replayed {total:,} questions")


if __name__ == "__main__":
    replay(Path(sys.argv[1]))
