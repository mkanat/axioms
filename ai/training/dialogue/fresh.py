"""Check each complete six-position target against every older speech and visible prompt."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.corpus.speech.prepare import DEST
from ai.training.dialogue.generate import SHORT
from ai.training.dialogue.pairs import BASE, END
from ai.training.dialogue.references import Training
from ai.training.dialogue.steps import predictions

if TYPE_CHECKING:
    from ai.training.dialogue.references import Words


def includes(source: Words, query: Words) -> bool:
    """Match an exact ordered interval, never a substring of a word."""
    return any(
        source[j : j + len(query)] == query
        for j, w in enumerate(source)
        if w == query[0]
    )


class Six:
    """Separate six-position recovery from repetition of an old phrase."""

    def __init__(self) -> None:
        """Use the full training index regardless of the writing variant."""
        self.index = Index(DEST / "index")
        self.known: dict[Words, bool] = {}
        self.groups: Counter[str] = Counter()
        self.hits: dict[tuple[str, str], Counter[Words]] = defaultdict(Counter)

    def observe(
        self, target: Words, q: Words, prefix: Words, paths: dict[str, Words]
    ) -> None:
        """Classify each fixed target before counting exact hits."""
        if len(target) != 6 or END in target:
            return
        if target not in self.known:
            self.known[target] = self.index.contains(self.index.encode(target))
        old = self.known[target]
        visible = includes(q, target) or includes(prefix, target)
        groups = ["all", "old" if old else "unseen"]
        if visible:
            groups.append("visible")
        if not old and not visible:
            groups.append("new")
        if not prefix:
            groups.append("question-only")
        self.groups.update(groups)
        for method in SHORT:
            if paths[method] == target:
                for name in groups:
                    self.hits[(name, method)][target] += 1

    def save(self, split: str) -> None:
        """Report denominators, total matches, distinct continuations and concentration."""
        with (BASE / split / "six.tsv").open("w", encoding="utf-8") as out:
            print(
                "group",
                "method",
                "cases",
                "exact",
                "different",
                "most-repeated",
                sep="\t",
                file=out,
            )
            for name, n in sorted(self.groups.items()):
                for method in SHORT:
                    if method in {"raw", "switch", "untested"}:
                        continue
                    hits = self.hits[(name, method)]
                    print(
                        name,
                        method,
                        n,
                        hits.total(),
                        len(hits),
                        max(hits.values(), default=0),
                        sep="\t",
                        file=out,
                    )


def measure(split: str) -> None:
    """Count six-token windows only when all six positions were spoken."""
    (BASE / split).mkdir(exist_ok=True)
    score = Six()
    for p, k, paths, _ in predictions(split, Training.load(), controls=False):
        score.observe(p.r[k : k + 6], p.q, p.r[:k], paths)
    score.save(split)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    measure(parser.parse_args().split)
