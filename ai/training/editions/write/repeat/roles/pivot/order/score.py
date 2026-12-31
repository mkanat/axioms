"""Count necessary changes, unnecessary changes and the exact position used."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.write.repeat.controlled import Trial
from ai.training.editions.write.repeat.roles.pivot.inputs import all_blocks
from ai.training.editions.write.repeat.roles.pivot.order.align import METHODS
from ai.training.editions.write.repeat.roles.pivot.order.read import judgments
from ai.training.editions.write.repeat.roles.pivot.order.requests import (
    DATA,
    MODES,
    group,
)
from ai.training.editions.write.repeat.roles.pivot.order.run import ARMS, answered
from ai.training.editions.write.repeat.roles.twins.score import Pair, Together, first

if TYPE_CHECKING:
    from collections.abc import Iterator


class Group(NamedTuple):
    """Four modern instructions, each written for one listener and for several."""

    mode: str
    subject: Pair
    obj: Pair
    same: Pair
    other: Pair
    locations: list[dict[str, int]]
    earlier: int
    later: int

    def main(self) -> tuple[Trial, ...]:
        """Return the four requests requiring both different roles."""
        return (*self.subject.by_number(), *self.obj.by_number())

    def control(self) -> tuple[Trial, ...]:
        """Return both orders for each number where the role should stay fixed."""
        return (*self.same.by_number(), *self.other.by_number())

    def panels(self, votes: dict[str, list[str]]) -> Iterator[str]:
        """Keep difficult and confirmed questions in view."""
        yield "all"
        key = self.subject.key + self.mode[0]
        if key + "a" in votes:
            yield "read"
            if votes[key + "a"] == ["S", "S"] and votes[key + "b"] == ["O", "O"]:
                yield "confirmed"
        if all(t.state.noisy for t in self.main()):
            yield "noisy"


def sets() -> Iterator[Group]:
    """Validate the sealed answers against the independent reference order."""
    records = iter(answered())
    for b in all_blocks():
        for m in MODES:
            sample = group(b, m)
            trials = [[next(records) for _ in range(4)] for item in sample]
            for i, start in enumerate(("early", "near")):
                pairs = []
                locations = []
                for item, forms in zip(sample, trials, strict=True):
                    a, c = (Trial.read(*forms[k][:2]) for k in (i, i + 2))
                    if (
                        a.t.y != item.p.singular
                        or c.t.y != item.p.plural
                        or a.t.kind != start
                    ):
                        raise ValueError("Unexpected answer")
                    if a.t.q.prefix[1:] != c.t.q.prefix[1:]:
                        raise ValueError("Other hints to number")
                    locations.extend((forms[i][2], forms[i + 2][2]))
                    pairs.append(Pair(b.key[:-2], b.key, start, item.p.label, a, c))
                p, q, r, t = pairs
                if r.role != t.role or p.role == q.role:
                    raise ValueError("Different questions")
                block = Group(m, p, q, r, t, locations, sample[0].first, sample[0].last)
                if (
                    start == "early"
                    and len(
                        {
                            trial.t.q.prefix[1:]
                            for trial in (*block.main(), *block.control())
                        }
                    )
                    != 1
                ):
                    raise ValueError("Difference visible too soon")
                yield block
    if next(records, None) is not None:
        raise ValueError("Extra answers")


@dataclass
class Score:
    """Require the right words both where the order matters and where it does not."""

    n: int = 0
    reached: int = 0
    earlier: int = 0
    later: int = 0
    differ: int = 0
    word: int = 0
    swap: int = 0
    two: int = 0
    six: int = 0
    whole: int = 0
    checked: int = 0
    unnecessary: int = 0
    same_right: int = 0
    all_eight: int = 0

    def add(self, g: Group, k: int) -> None:
        """Read the issued text itself, retaining the earlier errors."""
        t = Together()
        t.add(g.subject, g.obj, k)
        self.n += 1
        self.reached += t.reached
        arm = ARMS[k]
        if arm in METHODS:
            self.earlier += all(v[arm] == g.earlier for v in g.locations[:4])
            self.later += all(v[arm] == g.later for v in g.locations[:4])
        self.differ += t.differ
        self.word += t.word
        self.swap += t.reverse
        self.two += t.two
        self.six += t.six
        self.whole += t.whole
        a = g.control()
        ready = all(x.state.reached for x in a)
        self.checked += ready
        self.unnecessary += ready and any(
            first(a[i], k) != first(a[i + 2], k) for i in (0, 1)
        )
        right = all(x.hit(k).word for x in a)
        self.same_right += right
        self.all_eight += t.word and right


def score() -> None:
    """Summarize observations by author and the supplied opening."""
    counts: dict[tuple[str, ...], Score] = defaultdict(Score)
    votes = judgments()
    for g in sets():
        for panel in g.panels(votes):
            for k, arm in enumerate(ARMS):
                counts[(g.subject.author, g.subject.start, g.mode, panel, arm)].add(
                    g, k
                )
    with (DATA / "study.tsv").open("w", encoding="utf-8") as f:
        print(
            "author",
            "start",
            "mode",
            "panel",
            "method",
            *vars(Score()),
            sep="\t",
            file=f,
        )
        for keys, tally in counts.items():
            print(*keys, *vars(tally).values(), sep="\t", file=f)


if __name__ == "__main__":
    score()
