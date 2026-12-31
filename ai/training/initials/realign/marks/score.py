"""Compare frozen openings with the authors' continuations and audit the switches."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.initials.inventory import following
from ai.training.initials.novel import labels
from ai.training.initials.realign.marks.assign import HERE, METHODS
from ai.training.initials.realign.marks.write import ARM, HEAD, readout
from ai.training.initials.realign.paths import WORK
from ai.training.initials.realign.writing import MODES, WRITERS, replay
from ai.training.initials.score import Comparison, records

if TYPE_CHECKING:
    from ai.training.initials.realign.writing import Generated
    from ai.training.initials.score import Row

CONTRASTS = (
    ("cross-cross", "cross-near"),
    ("keep-keep", "keep-near"),
    ("cross-cross", "keep-keep"),
    ("keep-keep", "near-near"),
    ("cross-cross", "near-near"),
    ("cross-old", "cross-near"),
    ("keep-old", "keep-near"),
    ("cross-cross", "cross-old"),
    ("keep-keep", "keep-old"),
    ("near-cross", "near-near"),
    ("near-keep", "near-near"),
)
PRIMARY = CONTRASTS[0]
type Output = dict[str, tuple[str, ...]]


class Decisions(NamedTuple):
    """Separate the alternatives, the switch, and the final continuation."""

    literal: dict[str, tuple[str, str]]
    choices: dict[str, Generated]
    texts: Output

    @classmethod
    def parse(cls, row: Row, line: str, previous: str) -> Decisions:
        """Check every previous decision made with the old signs."""
        (r, c), literal, choices = readout(line)
        old = replay(previous, row)
        if (r, c) != (row.example.row, row.example.column):
            raise ValueError("Opening mismatch")
        if literal["near"] != (row.outputs["z.literal"], row.outputs["pair.literal"]):
            raise ValueError("Original literal decisions differ")
        if any(old[k] != choices[k + "-near"] for k in METHODS):
            raise ValueError("Original assignment decisions differ")
        texts: Output = {}
        for treatment, choice in choices.items():
            a, b = treatment.split("-")
            z, pair = literal[b if b != "old" else "near"]
            fixed = (
                choice.text + " )"
                if old[a].pair_checked and choice.text
                else literal["near"][1]
            )
            texts[treatment] = (
                *choice.outputs(z, pair, old=old[a].pair_checked)[:-1],
                fixed,
            )
        return cls(literal, choices, texts)


def groups(row: Row) -> tuple[str, ...]:
    """Keep all trials and report disjoint ordinary and actual short-form slices."""
    g = row.location.groups
    specific = tuple(k for k in ("body", "start", "clear", "folded", "fresh") if k in g)
    return ("form" if "form" in g else "ordinary", *specific)


class Tally:
    """Evaluate all treatments on the same openings."""

    def __init__(self) -> None:
        """Initialize the paired comparisons and workload totals."""
        _, self.folded = labels()
        self.n: Counter[str] = Counter()
        self.right: dict[str, Counter[str]] = defaultdict(Counter)
        self.versus: dict[tuple[str, str, str], Comparison] = defaultdict(Comparison)
        self.new: dict[str, Counter[str]] = defaultdict(Counter)
        self.used: dict[str, Counter[str]] = defaultdict(Counter)
        self.breakdown: dict[str, Comparison] = defaultdict(Comparison)

    def changed(self, d: Decisions, row: Row, goal: str) -> None:
        """Separate changes into a switch, different initials or a different fallback."""
        new, old = PRIMARY
        v = d.texts[new][4]
        u = d.texts[old][4]
        if u == v:
            return
        use = d.choices[new].pair_checked, d.choices[old].pair_checked
        kind = {
            (True, True): "initials",
            (False, False): "literal",
            (True, False): "on",
            (False, True): "off",
        }[use]
        self.breakdown[kind].add(row.location.page, v, u, goal)

    def activations(self, d: Decisions, goal: str) -> None:
        """Count proposals independently of the actual spelling."""
        for k, choice in d.choices.items():
            for m, used in zip(MODES[1:-1], choice[1:], strict=True):
                if used:
                    self.used[m][k] += 1
            if choice.pair_checked and choice.text not in self.folded:
                self.new[k]["proposed"] += 1
                self.new[k]["correct"] += d.texts[k][4] == goal

    def trial(
        self, condition: str, page: str, goal: str, answers: dict[str, str]
    ) -> None:
        """Score all opportunities before looking at changes."""
        self.n[condition] += 1
        for k, t in answers.items():
            if t == goal:
                self.right[condition][k] += 1
        for a, b in CONTRASTS:
            if answers[a] != answers[b]:
                self.versus[(condition, a, b)].add(page, answers[a], answers[b], goal)

    def add(self, row: Row, d: Decisions) -> None:
        """Verify short spellings and both open continuations at each mark."""
        e = row.example
        z = following(e.later, 1)
        pair = following(e.later, 2)
        self.activations(d, pair)
        self.changed(d, row, pair)
        for k, (one, two) in d.literal.items():
            if one == z:
                self.right["z.literal"][k] += 1
            if two == pair:
                self.right["pair.literal"][k] += 1
        for i, (m, goal) in enumerate(
            zip(MODES, (e.answer(), z, z, pair, pair, pair), strict=True)
        ):
            if goal:
                answers = {k: v[i] for k, v in d.texts.items()}
                self.trial(m, row.location.page, goal, answers)
                if m == "pair.prefer":
                    for g in groups(row):
                        self.trial(g, row.location.page, goal, answers)

    def report(self) -> None:
        """Report gains and losses by opening and page, counting ties on changed pages."""
        print("position n", *METHODS)
        for k in ("z.literal", "pair.literal"):
            print(k, self.n["pair.prefer"], *(self.right[k][s] for s in METHODS))
        print("condition n", *ARM)
        for condition, n in self.n.items():
            print(condition, n, *(self.right[condition][k] for k in ARM))
            if condition in self.used:
                print(condition + ".used", n, *(self.used[condition][k] for k in ARM))
        for item in ("proposed", "correct"):
            print(
                "pair.prefer.absent." + item,
                self.n["pair.prefer"],
                *(self.new[k][item] for k in ARM),
            )
        print(
            "condition new old changed gain loss net pages+ tied_changed_pages pages- min_without_one max_without_one"
        )
        for name in self.n:
            for a, b in CONTRASTS:
                if name in MODES or (a, b) == PRIMARY:
                    print(name, a, b, *self.versus[(name, a, b)].totals())
        for name in ("initials", "literal", "on", "off"):
            print("pair.prefer." + name, *PRIMARY, *self.breakdown[name].totals())


def score(split: str) -> None:
    """Read the previously sealed output files in lockstep."""
    tally = Tally()
    with (
        (HERE / f"{split}.outputs").open(encoding="utf-8") as out,
        (WORK / f"{split}.writing").open(encoding="utf-8") as previous,
    ):
        if (
            tuple(out.readline().split()) != HEAD
            or tuple(previous.readline().split()[4:]) != WRITERS
        ):
            raise ValueError("Unexpected output header")
        for row, line, old in zip(records(split), out, previous, strict=True):
            tally.add(row, Decisions.parse(row, line, old))
    tally.report()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    score(parser.parse_args().split)
