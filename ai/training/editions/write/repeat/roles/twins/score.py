"""Measure both numbers in each role, then require all four outputs at once."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.write.repeat.controlled import Count, Trial
from ai.training.editions.write.repeat.roles.twins.read import valid
from ai.training.editions.write.repeat.roles.twins.run import (
    ARMS,
    SPLITS,
    prompts,
    replies,
)
from ai.training.editions.write.repeat.roles.twins.verify import AUTHORS, DATA, verify

if TYPE_CHECKING:
    from collections.abc import Iterator


class Pair(NamedTuple):
    """The requests with singular and plural openings."""

    author: str
    key: str
    start: str
    role: str
    a: Trial
    b: Trial

    def near(self) -> tuple[str, str]:
        """Read the two adjacent Masses from the source around the repeat."""
        q = self.a.t.q
        return q.x[q.j - 1], q.x[q.j + 1]

    def by_number(self) -> tuple[Trial, Trial]:
        """Keep the requested order explicit."""
        return self.a, self.b


def trials(split: str) -> Iterator[Pair]:
    """Check that only the opening distinguishes the requested numbers."""
    seq = iter(replies(split))
    seen = set()
    for i, p in enumerate(prompts(split)):
        if p.source in seen:
            raise ValueError("Repeated source")
        seen.add(p.source)
        author = p.key[:-2] if split == "pilot" else p.key[:-3]
        rows = [Trial.read(*next(seq)) for _ in range(4)]
        for k, name in enumerate(("early", "near")):
            a, b = rows[k], rows[k + 2]
            if a.t.q.prefix[1:] != b.t.q.prefix[1:]:
                raise ValueError("Extra evidence of number")
            for t, form in ((a, "singular"), (b, "plural")):
                if (t.t.row, t.t.kind, t.t.label) != (i, name, p.label + "-" + form):
                    raise ValueError("Wrong order")
            if name == "near" and a.continuation(0) != b.continuation(0):
                raise ValueError("Control accessed distant position")
            yield Pair(author, p.key[:-1], name, p.label, a, b)
    if next(seq, None) is not None:
        raise ValueError("Extra answer")


def first(t: Trial, k: int) -> str:
    """Retain an explicit miss for a position already passed."""
    y = t.continuation(k)
    return y[0] if y else ""


@dataclass
class Together:
    """Both versions of each role on the identical three-position interval."""

    n: int = 0
    reached: int = 0
    differ: int = 0
    singular: int = 0
    singular_reverse: int = 0
    plural: int = 0
    plural_reverse: int = 0
    word: int = 0
    reverse: int = 0
    two: int = 0
    six: int = 0
    whole: int = 0

    def add(self, s: Pair, o: Pair, k: int) -> None:
        """Count correct distinctions and the very same choices reversed."""
        quartet = (*s.by_number(), *o.by_number())
        reached = all(t.state.reached for t in quartet)
        self.n += 1
        self.reached += reached
        a, b, c, d = (first(t, k) for t in quartet)
        w, x, y, z = (t.key().second for t in quartet)
        self.differ += reached and a != c and b != d
        self.singular += (a, c) == (w, y)
        self.singular_reverse += (a, c) == (y, w)
        self.plural += (b, d) == (x, z)
        self.plural_reverse += (b, d) == (z, x)
        self.word += (a, b, c, d) == (w, x, y, z)
        self.reverse += (a, b, c, d) == (y, z, w, x)
        self.two += all(t.hit(k).two for t in quartet)
        self.six += all(t.hit(k).six for t in quartet)
        self.whole += all(t.r.answer[k] == t.state.reference for t in quartet)


def verify_pair(s: Pair, o: Pair) -> None:
    """Check the identical immediate conditions on both sides of the contrast."""
    if s.near() != o.near() or (s.role, o.role) != ("subject", "object"):
        raise ValueError("Unmatched immediate neighbors")
    same = s.key == o.key and s.start == o.start
    if not same or tuple(z.key().prior for z in s.by_number()) != tuple(
        z.key().prior for z in o.by_number()
    ):
        raise ValueError("Different prior forms")
    if s.start == "near":
        k = ARMS.index("letters")
        for u, v in zip(s.by_number(), o.by_number(), strict=True):
            if first(u, k) != first(v, k):
                raise ValueError("Immediate control received unequal cues")


def matched(separate: list[Pair]) -> None:
    """Verify identical immediate conditions and compare both contexts jointly."""
    summary: dict[tuple[str, str, str, str], Together] = defaultdict(Together)
    if len(separate) != len(AUTHORS) * 12 * 4:
        raise ValueError("Incomplete contrasts")
    accepted = valid()
    for i in range(0, len(separate), 4):
        for j in range(2):
            s, o = separate[i + j], separate[i + j + 2]
            verify_pair(s, o)
            prev = s.near()[0]
            labels = ["all", prev if prev in {"before", "after"} else "other"]
            if s.key in accepted:
                labels.append("confirmed")
            if all(t.state.noisy for t in (*s.by_number(), *o.by_number())):
                labels.append("noisy")
            for label in labels:
                for k, method in enumerate(ARMS):
                    summary[(s.author, s.start, label, method)].add(s, o, k)
    with (DATA / "contrast.tsv").open("w", encoding="utf-8") as f:
        print("author", "start", "panel", "method", *vars(Together()), sep="\t", file=f)
        for key, c in summary.items():
            print(*key, *vars(c).values(), sep="\t", file=f)


def run(split: str) -> None:
    """Keep marginal successes on each role separate from jointly correct pairs."""
    if split == "matched":
        for name in AUTHORS:
            verify(name)
    units = list(trials(split))
    counts: dict[tuple[str, str, str, str], Count] = defaultdict(Count)
    for pair in units:
        for k, method in enumerate(ARMS):
            counts[(pair.author, pair.start, pair.role, method)].add(pair.a, pair.b, k)
    with (DATA / f"{split}.tsv").open("w", encoding="utf-8") as f:
        print("author", "start", "role", "method", *vars(Count()), sep="\t", file=f)
        for key, c in counts.items():
            print(*key, *vars(c).values(), sep="\t", file=f)
    if split == "matched":
        matched(units)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SPLITS)
    run(parser.parse_args().split)
