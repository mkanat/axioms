"""Check the inferred omissions on independent examples with exactly one alignment."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.initials.collect import sign
from ai.training.initials.novel import locations
from ai.training.initials.realign.marks.assign import recover
from ai.training.initials.realign.paths import markers, paths
from ai.training.initials.scan import examples
from ai.training.initials.score import Comparison

if TYPE_CHECKING:
    from ai.training.initials.collect import Words
    from ai.training.initials.novel import Location


ORDER = ("near", "keep", "cross", "single", "lower")
type Predictions = dict[str, bool]


class Check:
    """Collect omission decisions independently of any writing outcome."""

    def __init__(self) -> None:
        """Keep one count per interior word position, including repeated names."""
        self.n = 0
        self.gaps = 0
        self.words: set[str] = set()
        self.right: Counter[str] = Counter()
        self.called: Counter[str] = Counter()
        self.hit: Counter[str] = Counter()
        self.pages = Comparison()
        self.lexical = Comparison()

    def add(self, place: Location, w: str, b: str, answers: Predictions) -> None:
        """Count the projected reading for this one spelling."""
        self.n += 1
        self.words.add(w)
        self.gaps += b == "0"
        for k, omitted in answers.items():
            self.right[k] += omitted == (b == "0")
            self.called[k] += omitted
            self.hit[k] += omitted and b == "0"
        new = "0" if answers["cross"] else "1"
        old = "0" if answers["near"] else "1"
        self.pages.add(place.page, new, old, b)
        self.lexical.add(w, new, old, b)


class Panels:
    """Separate article overlap and repeated word and spelling pairs."""

    def __init__(self) -> None:
        """Read only the established training signs for prediction."""
        self.skip = recover()
        self.skip["single"] = markers()["0123"]
        self.seen: set[tuple[str, str]] = set()
        self.panels: dict[str, Check] = defaultdict(Check)
        self.changes: dict[str, Counter[str]] = defaultdict(Counter)

    def check(self, place: Location, words: Words, short: str, mask: str) -> None:
        """Use neither boundary in testing an interior omission."""
        for w, b in zip(words[1 - len(mask) : -1], mask[1:-1], strict=True):
            if sign(w) == ".":
                continue
            choices = {k: w in v for k, v in self.skip.items()}
            choices["lower"] = sign(w) == "l"
            groups = ["all"]
            if (w, short) not in self.seen:
                self.seen.add((w, short))
                groups.append("once")
            if "clear" in place.groups:
                groups.append("clear")
            if choices["near"] != choices["cross"]:
                groups.append("added" if choices["cross"] else "removed")
                self.changes[w][b] += 1
            for group in groups:
                self.panels[group].add(place, w, b, choices)

    def report(self) -> None:
        """Count gains and losses by spelling and by article separately."""
        print("group n words omissions rule correct marked true_omissions")
        for g, panel in self.panels.items():
            for k in ORDER:
                print(
                    g,
                    panel.n,
                    len(panel.words),
                    panel.gaps,
                    k,
                    panel.right[k],
                    panel.called[k],
                    panel.hit[k],
                )
        print(
            "group unit changed gain loss net units+ tied_units units- min_without_one max_without_one"
        )
        for g, panel in self.panels.items():
            print(g, "page", *panel.pages.totals())
            print(g, "word", *panel.lexical.totals())
        print("changed_word now_marked omitted retained")
        for w, counts in sorted(self.changes.items()):
            print(w, int(w in self.skip["cross"]), counts["0"], counts["1"])


def examine(split: str) -> None:
    """Find positional witnesses solely for the separate omission check."""
    checks = Panels()
    n = 0
    for e, loc in zip(examples(split), locations(split), strict=True):
        if (e.row, e.column) != (loc.row, loc.col):
            raise ValueError("Inconsistent coordinates")
        short = e.answer()
        options = paths(e.prior, short)
        if len(options) == 1:
            n += 1
            checks.check(loc, e.prior, short, options[0])
    print("Unique alignments", n)
    checks.report()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    examine(parser.parse_args().split)
