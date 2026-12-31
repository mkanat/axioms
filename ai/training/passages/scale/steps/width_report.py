"""Compare continued exact recovery with and without revisiting a state."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import ROOT
from ai.training.passages.scale.prepare import END, WORK
from ai.training.passages.scale.steps.interior import windows
from ai.training.passages.scale.steps.report import HORIZONS, Score
from ai.training.passages.scale.steps.run import WIDTH
from ai.training.passages.scale.steps.width import LIMIT

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.passages.scale.steps.report import Record

type Trial = tuple[
    str, int, str, int, list[str], list[int], list[str], int, int, list[str]
]
type Panel = tuple[str, int, int, str]


@dataclass
class Stops:
    """Track revisited pairs separately from repeated decision states."""

    n: int = 0
    pairs: int = 0
    end: int = 0
    empty: int = 0
    loops: Counter[tuple[str, ...]] = field(default_factory=Counter)

    def add(self, trial: Trial, limit: int) -> None:
        """Distinguish repeated pairs from loops with three origins."""
        _, _, _, _, words, _, _, pair, repeat, loop = trial
        self.n += 1
        if pair <= limit:
            self.pairs += 1
        if repeat <= limit:
            self.loops[tuple(loop)] += 1
        if END in words[:limit]:
            self.end += 1
        elif len(words) < limit:
            self.empty += 1


def summarize(root: Path, split: str) -> None:
    """Keep identical prompt sets for both widths and controls."""
    work = WORK / root.name / split
    inside = windows(root, split)
    scores: dict[Panel, Score] = defaultdict(Score)
    states: dict[tuple[int, int, str], Stops] = defaultdict(Stops)
    with (work / "width.jsonl").open(encoding="utf-8") as source:
        for line in source:
            trial: Trial = json.loads(line)
            doc, i, rule, width, words, shares, reference, _, _, _ = trial
            record: Record = (doc, i, rule, "", words, [], shares, reference, [])
            for limit in (WIDTH, LIMIT):
                states[(limit, width, rule)].add(trial, limit)
            for h in HORIZONS:
                if len(reference) < h:
                    continue
                scores[("all", h, width, rule)].add(record, h)
                if inside.get(i) and all(w.isalpha() for w in reference[:h]):
                    scores[("inside", h, width, rule)].add(record, h)
    with (work / "width.tsv").open("w", encoding="utf-8") as output:
        print(
            "group",
            "positions",
            "width",
            "rule",
            "n",
            "exact",
            "weighted",
            "macro_pp",
            "up",
            "equal",
            "down",
            sep="\t",
            file=output,
        )
        for key, score in sorted(scores.items()):
            baseline = scores[(*key[:3], "train")]
            print(*key, *score.results(baseline), sep="\t", file=output)
    write_states(work, states)


def write_states(work: Path, states: dict[tuple[int, int, str], Stops]) -> None:
    """Write cycle counts, including the most frequent rotation."""
    with (work / "states.tsv").open("w", encoding="utf-8") as output:
        print(
            "limit",
            "width",
            "rule",
            "n",
            "end",
            "empty",
            "pair",
            "cycle",
            "common",
            "loop",
            sep="\t",
            file=output,
        )
        for key, state in sorted(states.items()):
            loop, common = state.loops.most_common(1)[0] if state.loops else ((), 0)
            print(
                *key,
                state.n,
                state.end,
                state.empty,
                state.pairs,
                state.loops.total(),
                common,
                json.dumps(loop),
                sep="\t",
                file=output,
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=["wiki", "pg19"])
    parser.add_argument("split", choices=["dev", "test"])
    args = parser.parse_args()
    summarize(ROOT / args.corpus, args.split)
