"""Compare the actual assignment with exact exchanges among the visible slots."""

from __future__ import annotations

import json
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from math import comb, factorial
from typing import TYPE_CHECKING, NamedTuple

from ai.training.lexicon.observations.senses.fresh import ORDER
from ai.training.lexicon.observations.senses.screen import WORK
from ai.training.lexicon.observations.senses.support import sign
from ai.training.lexicon.observations.senses.training import TRAIN, numbers

if TYPE_CHECKING:
    from collections.abc import Iterator

RULES = ("signed", "any", "side", "distance")
UNIT = factorial(12)


class Exchange(NamedTuple):
    """Whether positions can change and their single and paired agreements."""

    change: bool
    single: Fraction
    joint: Fraction


class Answer(NamedTuple):
    """Uniform averages for one origin, using the unmodified visible columns."""

    uses: int
    slots: int
    scores: dict[str, Exchange]


def read() -> dict[int, Answer]:
    """Use exact integer numerators, including repeated word assignments."""
    counts = numbers(TRAIN / "exposure.bin")
    with (ORDER / "questions.tsv").open(encoding="ascii") as f:
        origins = {int(r.split()[0]): int(r.split()[1]) for r in f}
    data: dict[int, Answer] = {}
    with (ORDER / "answers.tsv").open(encoding="ascii") as f:
        for row in f:
            q, n, width, *values = map(int, row.split())
            score = {}
            for k, name in enumerate(RULES):
                change, m, j = values[3 * k : 3 * k + 3]
                score[name] = Exchange(
                    bool(change),
                    Fraction(m, width * UNIT),
                    Fraction(j, comb(width, 2) * UNIT),
                )
            total = counts[origins[q]]
            if n != min(total, 65536) or q in data or score["signed"].change:
                raise ValueError("Unexpected origin")
            data[q] = Answer(total, width, score)
    if origins.keys() != data.keys():
        raise ValueError("Missing request")
    return data


class Case(NamedTuple):
    """A given assignment and the alternative under the identical permutation rule."""

    source: str
    arm: str
    head: str
    strict: bool
    first: list[Answer]
    second: list[Answer]

    def margin(self, scope: str, *, joint: bool) -> Fraction:
        """Subtract exchanged assignment scores before averaging across questions."""
        result = Fraction()
        for signum, line in ((1, self.first), (-1, self.second)):
            for i, word in enumerate(line):
                support = word.scores[scope]
                result += (
                    signum
                    * (1 if i == 0 else -1)
                    * (support.joint if joint else support.single)
                )
        return result

    def panels(self, scope: str) -> Iterator[str]:
        """Keep the explicit opportunity and exposure subsets visible."""
        yield "all"
        if self.strict:
            yield "strict"
        change = [r[0].scores[scope].change for r in (self.first, self.second)]
        if any(change):
            yield "possible"
        if all(change):
            yield "both"
        if self.first[0].slots == self.second[0].slots:
            yield "same_size"
        if (
            len(self.first) == 2
            and self.first[0].uses.bit_length() == self.first[1].uses.bit_length()
        ):
            yield "same_band"


def cases(data: dict[int, Answer]) -> Iterator[Case]:
    """Require exact reproduction of each prior decision before comparing orders."""
    prior = {}
    with (WORK / "individual.tsv").open(encoding="utf-8") as f:
        for row in f:
            source, arm, x, _, _, _, _, joint, one, *_ = row.rstrip("\n").split("\t")
            prior[(source, arm, x)] = int(joint), int(one)
    with (ORDER / "key.jsonl").open(encoding="utf-8") as f:
        for row in f:
            source, arm, x, _, _, strict, (a, b) = json.loads(row)
            item = Case(
                source, arm, x, strict, [data[i] for i in a], [data[j] for j in b]
            )
            if source != "mixed":
                signed = tuple(
                    sign(item.margin("signed", joint=joint)) for joint in (True, False)
                )
                if prior.pop((source, arm, x)) != signed:
                    raise ValueError("Changed original decision")
            yield item
    if prior:
        raise ValueError("Missing earlier cases")


@dataclass
class Total:
    """A paired spelling comparison, retaining ties and the magnitude of the margin."""

    n: int = 0
    wins: int = 0
    losses: int = 0
    improved: int = 0
    declined: int = 0
    margin: Fraction = Fraction()

    def add(self, amount: Fraction, observed: Fraction) -> None:
        """Test the sign and report paired changes relative to the observed rule."""
        self.n += 1
        self.wins += amount > 0
        self.losses += amount < 0
        self.margin += amount
        self.improved += sign(observed) > sign(amount)
        self.declined += sign(observed) < sign(amount)

    def write(self, *key: str) -> None:
        """Report half credit for a tie alongside the raw counts."""
        ties = self.n - self.wins - self.losses
        print(
            *key,
            self.n,
            self.wins,
            ties,
            self.losses,
            f"{100 * (self.wins + ties / 2) / self.n:.2f}",
            f"{float(self.margin / self.n):.6f}",
            self.improved,
            self.declined,
            sep="\t",
        )


def report() -> None:
    """Evaluate directions, restricted permutations and residual agreements."""
    groups: defaultdict[tuple[str, ...], Total] = defaultdict(Total)
    for t in cases(read()):
        for joint in (True, False):
            direct = t.margin("signed", joint=joint)
            for scope in RULES[1:]:
                shuffled = t.margin(scope, joint=joint)
                for panel in t.panels(scope):
                    if panel != "all" and not joint:
                        continue
                    for key, v in (
                        ("observed", direct),
                        ("expected", shuffled),
                        ("difference", direct - shuffled),
                    ):
                        groups[
                            (
                                t.source,
                                t.arm,
                                scope,
                                panel,
                                "joint" if joint else "single",
                                key,
                            )
                        ].add(v, direct)
    print(
        "source\tarm\texchange\tpanel\tmeasure\tcomparison\tn\twins\tties\tlosses\tpercentage\tmean_margin\tdirect_wins\tdirect_losses"
    )
    for key, value in sorted(groups.items()):
        value.write(*key)


if __name__ == "__main__":
    report()
