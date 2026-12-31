"""Try three moving origins before falling back to the original pair."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import ROOT
from ai.training.passages.run import scrambled
from ai.training.passages.scale.prepare import END, WORK, paragraphs
from ai.training.passages.scale.steps.run import (
    WIDTH,
    Earlier,
    choose,
    training,
    visible,
)

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.passages.scale.prepare import Row
    from ai.training.passages.scale.steps.report import Record
    from ai.training.passages.scale.steps.run import Choices, Static

LIMIT = 2 * WIDTH
type State = tuple[str, ...]


def ordered(counts: Counter[str]) -> Choices:
    """Retain all top Masses in order of first witness."""
    high = max(counts.values(), default=0)
    return tuple(w for w, n in counts.items() if n == high)


@dataclass
class Local:
    """Counts of jointly occupied positions in earlier paragraphs."""

    shorter: Earlier = field(default_factory=Earlier)
    triples: dict[State, Counter[str]] = field(
        default_factory=lambda: defaultdict(Counter[str])
    )

    def add(self, words: list[str]) -> None:
        """Keep holes out of every matched position."""
        self.shorter.add(words)
        for i in range(3, len(words)):
            if all(words[i - 3 : i + 1]):
                self.triples[tuple(words[i - 3 : i])][words[i]] += 1


@dataclass
class Extended:
    """Index the third preceding position within a paragraph."""

    training: Static
    cache: dict[State, Choices] = field(default_factory=dict)

    def triple(self, state: State) -> Choices:
        """Use corpus order retained inside each exact triple."""
        if state not in self.cache:
            data = self.training.index
            positions = data.witnesses(data.encode(state), 3)
            counts = Counter(data.text[p + 1] for p in positions)
            high = max(counts.values(), default=0)
            self.cache[state] = tuple(
                data.words[w] if w else END for w, n in counts.items() if n == high
            )
        return self.cache[state]

    def options(self, state: State, local: Local | None) -> Choices:
        """Use the strongest joint observation. Prefer local on equal strength."""
        if len(state) == 3:
            if local and state in local.triples:
                return ordered(local.triples[state])
            if best := self.triple(state):
                return best
        a = state[-2] if len(state) > 1 else ""
        return choose(
            (a, state[-1]),
            self.training.lookup,
            local.shorter.lookup if local else None,
        )


def generate(
    evidence: Extended, local: Local | None, prefix: list[str], width: int
) -> tuple[list[str], list[int]]:
    """Predict twelve positions or stop at the first end or abstention."""
    words: list[str] = []
    ties: list[int] = []
    for _ in range(LIMIT):
        state = tuple((prefix + words)[-width:])
        choices = evidence.options(state, local)
        if not choices:
            break
        words.append(choices[0])
        ties.append(len(choices))
        if words[-1] == END:
            break
    return words, ties


def weights(
    evidence: Extended,
    local: Local | None,
    prefix: list[str],
    width: int,
    reference: list[str],
) -> list[int]:
    """Score only branches that have retained exact recovery to this point."""
    denominator = 1
    result: list[int] = []
    for j, target in enumerate(reference):
        state = tuple((prefix + reference[:j])[-width:])
        choices = evidence.options(state, local)
        if target not in choices:
            break
        denominator *= len(choices)
        result.append(denominator)
    return result


def cycle(prefix: list[str], words: list[str], width: int) -> tuple[int, State]:
    """Find the first repeated state and canonical rotation of its loop."""
    seen: dict[State, int] = {}
    for j in range(len(words) + 1):
        if j and words[j - 1] == END:
            break
        state = tuple((prefix + words[:j])[-width:])
        if state in seen:
            loop = words[seen[state] : j]
            return j, min(tuple(loop[k:] + loop[:k]) for k in range(len(loop)))
        seen[state] = j
    return LIMIT + 1, ()


def paths(
    row: Row,
    evidence: Extended,
    sources: dict[str, Local | None],
    saved: Iterator[Record],
) -> Iterator[str]:
    """Verify the entire shorter path against the independent earlier run."""
    if row.cut is None:
        return
    prefix = row.words[max(0, row.cut - 3) : row.cut]
    for rule, local in sources.items():
        for width in (2, 3):
            words, ties = generate(evidence, local, prefix, width)
            truth = [*row.words, END][row.cut : row.cut + WIDTH]
            branches = weights(evidence, local, prefix, width, truth)
            repeat, loop = cycle(prefix, words, width)
            pair, _ = cycle(prefix, words, 2)
            if width == 2:
                prior = next(saved)
                if (
                    row.doc,
                    row.i,
                    rule,
                    words[:WIDTH],
                    ties[:WIDTH],
                    branches,
                    truth,
                ) != (*prior[:3], *prior[4:8]) or (prior[3] == "cycle") != (
                    repeat <= WIDTH
                ):
                    raise ValueError(f"Changed two-position path at {row.i}")
            yield json.dumps(
                [
                    row.doc,
                    row.i,
                    rule,
                    width,
                    words,
                    branches,
                    truth,
                    pair,
                    repeat,
                    loop,
                ]
            )


def run(root: Path, split: str) -> None:
    """Replay both origin counts with identical history and control masks."""
    work = WORK / root.name / split
    with (
        training(root) as train,
        (work / "steps.jsonl").open(encoding="utf-8") as file,
        (work / "width.jsonl").open("w", encoding="utf-8") as output,
    ):
        saved: Iterator[Record] = (json.loads(line) for line in file)
        evidence = Extended(train)
        doc = ""
        actual, shuffled = Local(), Local()
        for row in paragraphs(root, split):
            if doc != row.doc:
                doc = row.doc
                actual, shuffled = Local(), Local()
                print(doc, len(evidence.cache), "triple requests", flush=True)
            sources = {"train": None, "document": actual, "shuffled": shuffled}
            for line in paths(row, evidence, sources, saved):
                print(line, file=output)
            words = visible(row)
            actual.add(words)
            shuffled.add(scrambled(words, row.i))
        if next(saved, None) is not None:
            raise ValueError("Missing evaluation rows")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=["wiki", "pg19"])
    parser.add_argument("split", choices=["dev", "test"])
    args = parser.parse_args()
    run(ROOT / args.corpus, args.split)
