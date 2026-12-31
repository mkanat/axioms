"""Compare exact counts with generated drafts at all three intervention timings."""

from __future__ import annotations

import argparse
from collections import Counter

from ai.training.prose.opening.interior.live.check import Audit
from ai.training.prose.opening.interior.live.reader import Interior
from ai.training.prose.opening.interior.live.rollout.audit import sample
from ai.training.prose.opening.interior.live.rollout.exit.write import Experiment, draft
from ai.training.prose.opening.interior.live.rollout.report import cases
from ai.training.prose.opening.interior.live.rollout.step import COMPARE
from ai.training.prose.opening.interior.live.view import trained


def agreement(words: tuple[int, ...], expected: tuple[int, ...]) -> int:
    """Count only the exact initial positions."""
    for n, (x, y) in enumerate(zip(words, expected, strict=False)):
        if x != y:
            return n
    return min(len(words), len(expected))


def run(split: str) -> None:
    """Run the visible writer on the earlier sample's partial agreements."""
    jobs = sample(split)
    counts: Counter[str] = Counter()
    with Interior(trained()) as reader:
        check = Audit(reader, split)
        for start, _, route in cases(split):
            if route.i not in jobs:
                continue
            jobs.remove(route.i)
            e = start.entry
            visible = check.remap(tuple(check.data.row(e.row, e.cut)))
            for rule in COMPARE:
                if not 0 < route.at(0).options[rule].k < 6:
                    continue
                scores = Experiment(route, rule).scores()
                generated = {
                    method: draft(reader, visible, rule, method) for method in scores
                }
                expected = check.remap(route.expected)
                for method, g in generated.items():
                    words = g.words + ((0,) if g.stop == "End" else ())
                    n = agreement(words, expected)
                    if n != scores[method].hits:
                        raise ValueError(
                            (e.number, rule, method, "Different exact count")
                        )
                    counts["drafts"] += 1
                    counts["positions"] += len(words)
                    counts["matched"] += n
                counts[rule] += 1
            if not jobs:
                break
    if jobs:
        raise ValueError("Some sampled prompts absent")
    print(split)
    for name in (*COMPARE, "drafts", "positions", "matched"):
        print(name, counts[name])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
