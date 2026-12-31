"""Run every released writing check with a single scan of earlier captions."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.descriptions.meaning.lineage.history import read_history
from ai.training.descriptions.meaning.prepare import DATA
from ai.training.descriptions.meaning.write import breadth, effects, placements, score
from ai.training.descriptions.meaning.write.agreement import Analysis
from ai.training.descriptions.meaning.write.contrast import frequencies, intervention
from ai.training.descriptions.meaning.write.input import output, source
from ai.training.descriptions.meaning.write.transport import Study

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from ai.training.descriptions.meaning.write.score import Table


def assess(
    split: str, ratios: Sequence[int], modes: Sequence[str], *, pilot: bool
) -> None:
    """Use issue and scoring paths identical to the separate checks."""

    def directory(mode: str, ratio: int) -> Path:
        return output(pilot=pilot) / (split + "." + mode) / str(ratio)

    bank = source(pilot=pilot)
    extra = (
        answer
        for ratio in ratios
        for answer in breadth.generated(directory("blank", ratio))
    )
    ref = score.release(split, pilot=pilot, also=extra if "blank" in modes else ())
    history = read_history(bank)
    stages = {key: h.first for key, h in history.items()}
    study = Study(ref, history, DATA / (split + ".first.txt"))
    for mode in modes:
        for ratio in ratios:
            base = directory(mode, ratio)
            score.score(base, ref, mode)
            effects.analyze(base, ref, mode, stages)
            study.analyze(base, mode)
    if "blank" in modes:
        counts = frequencies(bank, study.paragraphs)
        for ratio in ratios:
            base = directory("blank", ratio)
            breadth.summarize(base, ref, history)
            if (base / "admit").is_dir():
                Analysis(ref, history, base).evaluate()
            if (base / "compose").is_dir():
                placements.analyze(base, ref, stages)
            rows: Table = []
            for group in ("answers", "cross"):
                if (base / group).is_dir():
                    rows.extend(intervention(study, base / group, counts))
            score.text_table(base / "contrast.tsv", rows)


def main() -> None:
    """Summarize release aggregates, keeping blank and prefix requests separate."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--ratio", nargs="+", type=int, default=(32, 128))
    parser.add_argument(
        "--mode", choices=("blank", "prefix"), nargs="+", default=("blank", "prefix")
    )
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    assess(args.split, args.ratio, args.mode, pilot=args.pilot)


if __name__ == "__main__":
    main()
