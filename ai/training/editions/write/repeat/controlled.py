"""Grade paired completions with number supplied only in the distant opening."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.write.repeat.cases import (
    AUTHORS,
    DATA,
    FRESH,
    TRANSFER,
    prompts,
)
from ai.training.editions.write.repeat.run import ARMS, replies
from ai.training.editions.write.repeat.score import Context, Hit
from ai.training.editions.write.repeat.verify import verify
from ai.training.editions.write.run import WIDE
from ai.training.editions.write.score import Exposure

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.editions.write.repeat.cases import Case
    from ai.training.editions.write.repeat.run import Response
    from ai.training.editions.write.run import Seq


class Key(NamedTuple):
    """Consecutive positions and a possibly distant preceding word."""

    prior: str
    second: str
    following: str


@dataclass
class History:
    """Check ordered triples using the target training rendering only."""

    pairs: set[Seq] = field(default_factory=set)
    ordered: set[Key] = field(default_factory=set)
    offsets: set[tuple[Key, int]] = field(default_factory=set)

    def enter(self, y: Seq, first: set[str]) -> None:
        """Look for any occurrence of the first word before the other two."""
        for j in range(len(y) - 1):
            self.pairs.add(y[j : j + 2])
            for i in range(j):
                if y[i] in first:
                    k = Key(y[i], y[j], y[j + 1])
                    self.ordered.add(k)
                    self.offsets.add((k, j - i))

    @classmethod
    def train(cls) -> History:
        """Use the authored words only to limit evaluation memory."""
        initial = {w[0] for p in prompts() for w in (p.singular, p.plural)}
        result = cls()
        for _, y in TRANSFER.examples("train"):
            result.enter(y, initial)
        return result


class Trial(NamedTuple):
    """Responses for one of the two supplied openings."""

    t: Case
    r: Response
    state: Context

    @classmethod
    def read(cls, t: Case, r: Response) -> Trial:
        """Use known positions in the two authored passages."""
        return cls(t, r, Context.read(t, r, t.locate()))

    def continuation(self, m: int) -> Seq:
        """Begin at this writer's own cut. A crossed position has no result."""
        c = self.r.current
        return () if c < 0 else self.r.answer[m][c:]

    def key(self) -> Key:
        """Both authored references have the same length as the source."""
        j = self.t.q.j
        y = self.t.y
        return Key(y[0], y[j], y[j + 1])

    def hit(self, m: int) -> Hit:
        """Check positions one, one through two and one through six."""
        return Hit.obtain(self.state, self.r.answer[m])


def paired() -> Iterator[tuple[str, str, str, Trial, Trial]]:
    """Match number at fixed source. Check the six visible local words directly."""
    answers = iter(replies(TRANSFER, FRESH))
    seen = set()
    for i, p in enumerate(prompts()):
        if p.source in seen:
            raise ValueError("Duplicated authored source")
        seen.add(p.source)
        group = [Trial.read(*next(answers)) for _ in range(4)]
        for k, name in enumerate(("early", "near")):
            a, b = group[k], group[k + 2]
            for z, number in [(a, "singular"), (b, "plural")]:
                if (z.t.row, z.t.kind, z.t.label) != (i, name, p.label + "-" + number):
                    raise ValueError("Mismatched prompt order")
            if a.t.q.prefix[1:] != b.t.q.prefix[1:]:
                raise ValueError("Other visible words differ")
            clean = all(z.state.reached and not z.state.noisy for z in (a, b))
            if name == "near" and (
                len(a.t.q.prefix) <= WIDE
                or a.t.q.prefix[-WIDE:] != b.t.q.prefix[-WIDE:]
                or a.continuation(0) != b.continuation(0)
                or not clean
            ):
                raise ValueError("Distant word leaked into local control")
            yield p.key[:-2], name, p.label, a, b
    if next(answers, None) is not None:
        raise ValueError("Extra answer")


def select(a: Trial, b: Trial, h: History, ex: Exposure) -> Iterator[str]:
    """Require novelty for at least one of the contrasting two-word agreements."""
    yield "all"
    if a.state.noisy and b.state.noisy:
        yield "noisy"
    elif (
        not a.state.noisy and not b.state.noisy and a.state.reached and b.state.reached
    ):
        yield "clean"
    else:
        yield "mixed_or_crossed"
    x = (a, b)
    if any(z.key()[1:] not in h.pairs for z in x):
        yield "pair_unseen"
    if any(z.key() not in h.ordered for z in x):
        yield "order_unseen"
    if any((z.key(), z.t.q.j) not in h.offsets for z in x):
        yield "distance_unseen"
    if all(" ".join(z.t.y[z.t.q.j : z.t.q.j + WIDE]) not in ex.seen for z in x):
        yield "sixes_unseen"


@dataclass
class Count:
    """Success on both requests or each alone."""

    n: int = 0
    reached: int = 0
    different: int = 0
    singular: int = 0
    plural: int = 0
    word: int = 0
    reversed: int = 0
    singular_two: int = 0
    plural_two: int = 0
    two: int = 0
    six: int = 0
    whole: int = 0

    def add(self, a: Trial, b: Trial, m: int) -> None:
        """Check both complete strings, including the supplied opening and End."""
        self.n += 1
        self.reached += a.state.reached and b.state.reached
        u, v = a.continuation(m), b.continuation(m)
        self.different += bool(u and v and u[0] != v[0])
        i, j = a.hit(m), b.hit(m)
        self.singular += i.word
        self.plural += j.word
        self.word += i.word and j.word
        self.reversed += bool(
            u and v and u[0] == b.key().second and v[0] == a.key().second
        )
        self.singular_two += i.two
        self.plural_two += j.two
        self.two += i.two and j.two
        self.six += i.six and j.six
        self.whole += (
            a.r.answer[m] == a.state.reference and b.r.answer[m] == b.state.reference
        )


def run() -> None:
    """Keep author and grammatical-role labels out of the writing program."""
    for name in AUTHORS:
        verify(name)
    h = History.train()
    ex = Exposure.build("test", words_only=False)
    counts: dict[tuple[str, str, str, str, str], Count] = defaultdict(Count)
    for author, start, role, a, b in paired():
        for group in select(a, b, h, ex):
            for m, arm in enumerate(ARMS):
                counts[(author, start, role, group, arm)].add(a, b, m)
    with (DATA / "controlled.tsv").open("w", encoding="utf-8") as f:
        print(
            "author",
            "start",
            "role",
            "panel",
            "method",
            *vars(Count()),
            sep="\t",
            file=f,
        )
        for k, c in counts.items():
            print(*k, *vars(c).values(), sep="\t", file=f)


if __name__ == "__main__":
    run()
