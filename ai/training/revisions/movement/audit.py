"""Replay observed and proposed movements from independent literal position checks."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.corpus.encyclopedia import split as partition
from ai.training.revisions.movement.data import COHORTS
from ai.training.revisions.movement.frames import END, START, VARIABLE
from ai.training.revisions.movement.oracle import discover
from ai.training.revisions.movement.run import Experiment
from ai.training.revisions.movement.score import observed, results
from ai.training.revisions.movement.write import Writer, score_pattern

if TYPE_CHECKING:
    from ai.training.revisions.movement.data import Pair, Words
    from ai.training.revisions.movement.score import Result


class Again:
    """Recover all compatible rules from their leftmost literal, without the C++ index."""

    def __init__(self, writer: Writer) -> None:
        """Use two literal positions in reading order, regardless of frequency."""
        self.writer = writer
        self.patterns: defaultdict[tuple[str, int, str], list[tuple[int, int]]] = (
            defaultdict(list)
        )
        self.limit = 0
        for i, r in enumerate(writer.prior.rules):
            anchors = [
                (j, w) for j, w in enumerate(r.frame.pattern) if w not in VARIABLE
            ]
            (j, a), (k, b) = anchors[:2]
            self.limit = max(self.limit, k - j)
            self.patterns[(a, k - j, b)].append((i, len(r.frame.left) - 1 - j))

    def calls(self, words: Words) -> list[int]:
        """Find matches by enumerating the old two-position witnesses."""
        enclosed = (START, *words, END)
        out = []
        for i, w in enumerate(enclosed):
            for d, z in enumerate(enclosed[i + 1 : i + self.limit + 1], start=1):
                for k, delta in self.patterns.get((w, d, z), ()):
                    at = i + delta
                    if score_pattern(self.writer.prior.rules[k], words, at):
                        out.extend((k, at))
        return out


def verify(pair: Pair, r: Result) -> None:
    """Locate proposed Collections by slicing, without joined strings or sentinel words."""
    start = r.choice.at
    end = start + len(r.p.old)
    left = pair.old[max(0, start - 2) : start]
    right = pair.old[end : end + 2]
    actual = pair.new

    def found(content: Words) -> bool:
        text = left + content + right
        for i in range(len(actual) - len(text) + 1):
            if start < 2 and i:
                continue
            j = i + len(text)
            if end + 2 > len(pair.old) and j != len(actual):
                continue
            if actual[i:j] == text:
                return True
        return False

    p = r.p
    claims = (p.new, p.old, p.original_order, p.original_surround, p.facing)
    recomputed = tuple(map(found, claims))
    if recomputed != (r.hit, r.stayed, r.fixed, r.order, r.facing):
        raise ValueError("Different occupied position")
    whole = (
        actual[:start] == pair.old[:start]
        and actual[start : start + len(p.new)] == p.new
        and actual[start + len(p.new) :] == pair.old[end:]
    )
    if whole != r.whole:
        raise ValueError("Different whole passage")


def audit(trial: Experiment) -> None:
    """Check every strict decision, each main hit and a systematic sample of all rows."""
    writer = Writer(trial.movements)
    matching = Again(writer)
    truth = observed(trial.directory / f"{trial.split}.mov")
    totals: Counter[str] = Counter()
    for row in results(trial, writer):
        pair = row.pair
        totals["rows"] += 1
        if partition(str(pair.ref.page)) != trial.split:
            raise ValueError("Wrong page partition")
        base = row.replies["all"]
        if not (
            row.index % 997 == 619
            or row.replies["whole"]
            or (base and (base.hit or base.majority))
        ):
            continue
        totals["selected"] += 1
        for r in row.replies.values():
            if r:
                verify(pair, r)
                totals["rated"] += 1
        actual = {(e.i, e.parts) for e in discover(pair)}
        if actual != truth.get(pair.ref.old_row, set()):
            raise ValueError("Distinct observed crossing")
        totals["observed"] += len(actual)
        options = writer.choose(pair.old, matching.calls(pair.old))
        expected = [r.choice if r else None for r in row.replies.values()]
        if expected != options:
            raise ValueError("Distinct choice from leftmost anchors")
    print(dict(totals), flush=True)
    with (trial.directory / f"{trial.split}.audit.tsv").open(
        "w", encoding="ascii"
    ) as f:
        for name, n in sorted(totals.items()):
            print(name, n, sep="\t", file=f)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cohort", choices=COHORTS)
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    args = parser.parse_args()
    audit(Experiment(args.cohort, args.split))
