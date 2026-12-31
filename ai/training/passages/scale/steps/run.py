"""Advance a visible origin through six positions without seeing the suffix."""

from __future__ import annotations

import argparse
import json
import subprocess
from collections import Counter, defaultdict
from contextlib import contextmanager
from dataclasses import dataclass
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.corpus.prepare import ROOT
from ai.training.passages.run import scrambled
from ai.training.passages.scale.prepare import END, WORK, paragraphs

if TYPE_CHECKING:
    from collections.abc import Callable, Generator
    from pathlib import Path
    from typing import IO

    from ai.training.passages.scale.prepare import Row

WIDTH = 6
type Pair = tuple[str, str]
type Choices = tuple[str, ...]
type Lookup = Callable[[Pair], Choices]


class Static:
    """Reuse every already counted query to the training index."""

    def __init__(self, index: Index, requests: IO[str], responses: IO[str]) -> None:
        """Keep the native index vocabulary, reserving code 0 for end."""
        self.index = index
        self.requests = requests
        self.responses = responses
        self.cache: dict[tuple[int, int], Choices] = {}

    def lookup(self, pair: Pair) -> Choices:
        """Return the highest counts at exactly the requested positions."""
        a, left = pair
        x = self.index.ids.get(a)
        y = self.index.ids.get(left)
        if x is None or not y:
            return ()
        key = (x, y)
        if key not in self.cache:
            print(x, y, file=self.requests, flush=True)
            line = self.responses.readline()
            if not line:
                raise ValueError("Training counter ended early")
            n, *items = map(int, line.split())
            if n != len(items):
                raise ValueError("Truncated response")
            self.cache[key] = tuple(self.index.words[k] if k else END for k in items)
        return self.cache[key]


@contextmanager
def training(root: Path, binary: Path = WORK / "next") -> Generator[Static]:
    """Ask only for origin IDs. No evaluation answers enter the counter."""
    index = Index(root / "index")
    with subprocess.Popen(
        [binary, root / "index"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
        bufsize=1,
    ) as child:
        if child.stdin is None or child.stdout is None:
            raise ValueError("No training counter")
        try:
            yield Static(index, child.stdin, child.stdout)
        finally:
            child.stdin.close()
        if child.wait():
            raise ValueError("Training lookup failed")


class Earlier:
    """Keep preceding paragraph counts, in order of first observation."""

    def __init__(self) -> None:
        """Start a document with no evidence."""
        self.counts: dict[Pair, Counter[str]] = defaultdict(Counter)

    def add(self, visible: list[str]) -> None:
        """Only add alignments that do not use a missing position."""
        for i in range(1, len(visible)):
            target, left = visible[i], visible[i - 1]
            if target and left:
                self.counts[("", left)][target] += 1
                if i > 1 and visible[i - 2]:
                    self.counts[(visible[i - 2], left)][target] += 1

    def lookup(self, pair: Pair) -> Choices:
        """Break ties by the first observation in this document."""
        counts = self.counts.get(pair)
        if not counts:
            return ()
        largest = max(counts.values())
        return tuple(w for w, n in counts.items() if n == largest)


def choose(pair: Pair, static: Lookup, local: Lookup | None) -> Choices:
    """Try both positions, then only the nearest. Local wins equal strength."""
    a, left = pair
    for key in (pair, ("", left)) if a else (pair,):
        if local and (choices := local(key)):
            return choices
        if choices := static(key):
            return choices
    return ()


@dataclass(frozen=True)
class Continuation:
    """A concrete greedy path, with all tie sizes and the terminal state."""

    words: list[str]
    ties: list[int]
    stop: str


def construct(pair: Pair, static: Lookup, local: Lookup | None) -> Continuation:
    """Only newly generated words can advance the current origins."""
    visited = {pair}
    words: list[str] = []
    ties: list[int] = []
    cycle = False
    for _ in range(WIDTH):
        options = choose(pair, static, local)
        if not options:
            return Continuation(words, ties, "empty")
        first = options[0]
        words.append(first)
        ties.append(len(options))
        if first == END:
            return Continuation(words, ties, "end")
        pair = (pair[1], first)
        cycle |= pair in visited
        visited.add(pair)
    return Continuation(words, ties, "cycle" if cycle else "limit")


def shares(
    pair: Pair, reference: list[str], static: Lookup, local: Lookup | None
) -> list[int]:
    """Compute exact denominators for the branch still matching all positions."""
    denominators: list[int] = []
    denominator = 1
    for target in reference:
        options = choose(pair, static, local)
        if target not in options:
            break
        denominator *= len(options)
        denominators.append(denominator)
        pair = (pair[1], target)
    return denominators


def visible(row: Row) -> list[str]:
    """Permanently mask every targeted position, even when generation stops."""
    words = [*row.words, END]
    if row.cut is not None:
        for j in range(row.cut, min(row.cut + WIDTH, len(words))):
            words[j] = ""
    return words


def run(root: Path, split: str) -> None:
    """Generate all paths for each cut before reading its reference."""
    work = WORK / root.name / split
    work.mkdir(parents=True, exist_ok=True)
    with (
        training(root) as corpus,
        (work / "steps.jsonl").open("w", encoding="utf-8") as output,
    ):
        doc = ""
        actual, shuffled = Earlier(), Earlier()
        for row in paragraphs(root, split):
            if doc != row.doc:
                doc = row.doc
                actual, shuffled = Earlier(), Earlier()
                print(doc, len(corpus.cache), "queries so far", flush=True)
            if row.cut is not None:
                pair = (
                    row.words[row.cut - 2] if row.cut >= 2 else "",
                    row.words[row.cut - 1],
                )
                policies: dict[str, Lookup | None] = {
                    "train": None,
                    "document": actual.lookup,
                    "shuffled": shuffled.lookup,
                }
                paths = {
                    rule: construct(pair, corpus.lookup, policy)
                    for rule, policy in policies.items()
                }
                reference = [*row.words, END][row.cut : row.cut + WIDTH]
                for rule, policy in policies.items():
                    path = paths[rule]
                    weights = shares(pair, reference, corpus.lookup, policy)
                    print(
                        json.dumps(
                            [
                                doc,
                                row.i,
                                rule,
                                path.stop,
                                path.words,
                                path.ties,
                                weights,
                                reference,
                                row.words[max(0, row.cut - 10) : row.cut],
                            ]
                        ),
                        file=output,
                    )
            words = visible(row)
            actual.add(words)
            shuffled.add(scrambled(words, row.i))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=["wiki", "pg19"])
    parser.add_argument("split", choices=["dev", "test"])
    args = parser.parse_args()
    run(ROOT / args.corpus, args.split)
