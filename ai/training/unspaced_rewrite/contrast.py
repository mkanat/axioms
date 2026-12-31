"""Check grouping, repeated spellings and the separate effect of cut repair."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.unspaced_rewrite.cuts import load, revised
from ai.training.unspaced_rewrite.learn import Source
from ai.training.unspaced_rewrite.score import (
    filter_echoes,
    reference,
    references,
    spelling,
    trials,
)

if TYPE_CHECKING:
    from ai.training.unspaced_rewrite.cuts import Divisions
    from ai.training.unspaced_rewrite.score import Labels, Reference, Trial

COMPARE = (
    ("inferred.rate", "inferred.before"),
    ("given.rate", "given.before"),
    ("inferred.rate", "given.rate"),
    ("inferred.before", "given.before"),
    ("inferred.before", "again.before"),
    ("inferred.rate", "again.rate"),
)
SUBSETS = {"exchange", "far", "distant", "cross"}


def macro[K](correct: Counter[K], count: Counter[K]) -> float:
    """Give every represented group equal weight."""
    return sum(correct[k] / n for k, n in count.items()) / len(count)


class Check:
    """Carry out the same checks on a fixed set of sources and targets."""

    def __init__(self) -> None:
        """Track both any-answer recovery and directed pair recovery."""
        self.groups: Counter[int] = Counter()
        self.hits: Counter[int] = Counter()
        self.families: Counter[tuple[str, ...]] = Counter()
        self.recalled: Counter[tuple[str, ...]] = Counter()
        self.source: set[int] = set()
        self.words: set[int] = set()
        self.repaired: set[int] = set()
        self.unchanged = 0
        self.lost = 0

    def count(
        self,
        t: Trial,
        rule: str,
        source: Reference,
        targets: list[Reference],
        divisions: Divisions,
    ) -> None:
        """Check both directions independently, including every source miss."""
        self.groups[source.group] += 1
        answer = t.answers.get(rule, ())
        for target in targets:
            change = spelling(source.letters, target.projected)
            self.families[change] += 1
            self.recalled[change] += target.letters == "".join(answer)
        if rule in t.letters:
            self.source.add(t.uid)
            self.hits[source.group] += 1
            self.unchanged += t.original
            if rule in t.words:
                self.words.add(t.uid)
            elif t.original:
                self.lost += 1
            fixed = tuple(revised(answer, divisions))
            if any(fixed == target.projected for target in targets):
                self.repaired.add(t.uid)

    def show(self) -> str:
        """Summarize concentration and the influence of original boundaries."""
        variety = sum(v > 0 for v in self.recalled.values())
        return (
            f"rows {len(self.source)}/{self.groups.total()} words {len(self.words)} "
            f"intact {self.unchanged} newly broken {self.lost} "
            f"recut {len(self.repaired)} +{len(self.repaired - self.words)} "
            f"-{len(self.words - self.repaired)} "
            f"groups {len(self.groups)} {macro(self.hits, self.groups):.3%} "
            f"pairs {self.recalled.total()}/{self.families.total()} "
            f"changes {variety}/{len(self.families)} {macro(self.recalled, self.families):.3%}"
        )


def run(panel: str) -> None:
    """Compare rules on identical test sources and report changes in both directions."""
    truth = reference(panel)
    labels = references(panel, truth)
    filter_echoes(truth, labels)
    subset: dict[int, Labels] = {
        uid: {k: v for k, v in tags.items() if k[2:] in SUBSETS}
        for uid, tags in labels.items()
    }
    subset = {uid: tags for uid, tags in subset.items() if tags}
    checks: dict[tuple[str, str], Check] = defaultdict(Check)
    for cuts in ("given", "inferred", "again"):
        divisions = load("full", "again") if cuts == "inferred" else {}
        for t in trials(Source(cuts, "full"), panel, truth, subset):
            targets = [truth[uid] for uid in subset[t.uid][t.label]]
            for rule in ("rate", "before"):
                checks[(t.label, f"{cuts}.{rule}")].count(
                    t, rule, truth[t.uid], targets, divisions
                )
    for key, result in sorted(checks.items()):
        print(*key, result.show())
    for tag in sorted({tag for tag, _ in checks}):
        for old, new in COMPARE:
            a, b = checks[(tag, old)], checks[(tag, new)]
            print(
                tag,
                old,
                "to",
                new,
                f"letters +{len(b.source - a.source)} -{len(a.source - b.source)}",
                f"words +{len(b.words - a.words)} -{len(a.words - b.words)}",
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=["dev", "test"])
    run(parser.parse_args().panel)
