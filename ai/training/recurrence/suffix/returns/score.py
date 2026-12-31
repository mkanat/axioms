"""Compare literal, one-origin and two-origin returns on the same visible prefixes."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.recurrence.ledger import SIMPLE, load, numbers, records, trials
from ai.training.recurrence.policy import use
from ai.training.recurrence.suffix.returns.write import OUTPUT

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.ledger import Record, Seq, Trial

VARIANTS = ("one", "shared", "own", "one_open", "shared_open", "own_open", "c_shared")


class Marked(NamedTuple):
    """A winning Collection containing a return, with at least two votes."""

    proposal: Seq
    width: int
    step: int

    def shift(self, prompt: Seq) -> Marked:
        """Keep the vote and relative offset, but start one Mass later."""
        q, w = self.step, self.width
        if self.proposal[q : q + w] != prompt[: min(w, 6 - q)]:
            raise ValueError("Incorrect return spelling")
        other = (*self.proposal[:q], *prompt[1 : 1 + w], *self.proposal[q + w :])
        return self._replace(proposal=other[:6])


type Options = dict[str, Marked | None]


def apply(text: str) -> Marked | None:
    """Preserve the same two-vote requirement as the original Move comparison."""
    if text == "-":
        return None
    x = numbers(text)
    w, n, q = x[0], x[1], x[5]
    return Marked(x[6:], w, q) if q < 6 and n >= 2 else None


def options(t: Trial, d: Record, e: Record) -> Options:
    """Validate the full suffix tally before applying any return."""
    for record in (d, e):
        if (int(record["row"]), int(record["cut"])) != (t.row, t.cut):
            raise ValueError("Different openings")
    whole = numbers(d["literal"])
    if (
        whole[6:] != t.replies["end_whole"]
        or d["sites"] != t.fixed["sites"]
        or whole[1:4]
        != (
            int(e["whole_votes"]),
            int(int(e["whole_ties"]) > 1),
            int(e["whole_origin"]),
        )
    ):
        raise ValueError("Different literal tally")
    if t.fixed["width"] == t.data["c"] and (
        d["c_literal"] != d["literal"] or d["c_shared"] != d["shared"]
    ):
        raise ValueError("Different votes on the same suffix")
    a: Options = {k: apply(d[k]) for k in VARIANTS}
    v = t.vote("move")
    a["prefer"] = (
        Marked(t.replies["move"], int(t.data["w"]), v.step) if use(v) else None
    )
    a["whole"] = None
    a["prefer_first"] = a["prefer"] or a["shared"]
    a["shared_first"] = a["shared"] or a["prefer"]
    a["prefer_own"] = a["prefer"] or a["own"]
    a["own_prefer"] = a["own"] or a["prefer"]
    for name in ("own", "shared"):
        m = a[name]
        a[name + "_shift"] = m.shift(t.visible) if m else None
    return a


@dataclass
class Tally:
    """Count six real Masses and row End separately."""

    selected: int = 0
    one: int = 0
    full: int = 0
    real: int = 0
    changed: int = 0
    gained: int = 0
    lost: int = 0
    pages: Counter[int] = field(default_factory=Counter)

    def add(self, t: Trial, m: Marked | None) -> None:
        """Each arm falls back to the same unmodified whole suffix vote."""
        baseline = t.replies["end_whole"]
        reply = m.proposal if m else baseline
        self.one += reply[0] == t.answer[0]
        hit = reply == t.answer
        self.full += hit
        if 0 in t.answer:
            return
        self.real += hit
        self.selected += m is not None
        if reply != baseline:
            self.changed += 1
            lost = t.answer == baseline
            self.gained += hit
            self.lost += lost
            if hit or lost:
                self.pages[t.row] += int(hit) - int(lost)

    def values(self) -> tuple[int, ...]:
        """Count each contributing page once in each direction."""
        return (
            self.one,
            self.full,
            self.real,
            self.selected,
            self.changed,
            self.gained,
            self.lost,
            sum(n > 0 for n in self.pages.values()),
            sum(n < 0 for n in self.pages.values()),
        )


@dataclass
class Comparison:
    """Measure which of two routes is right when the returned text differs."""

    n: int = 0
    both: int = 0
    different: int = 0
    left: int = 0
    right: int = 0
    both_left: int = 0
    both_right: int = 0

    def add(self, t: Trial, a: Marked | None, b: Marked | None) -> None:
        """Separate simultaneous marked proposals from differences in coverage."""
        if 0 in t.answer:
            return
        self.n += 1
        both = a is not None and b is not None
        self.both += both
        whole = t.replies["end_whole"]
        left = a.proposal if a else whole
        right = b.proposal if b else whole
        if left != right:
            self.different += 1
            self.left += left == t.answer
            self.right += right == t.answer
            self.both_left += both and left == t.answer
            self.both_right += both and right == t.answer


PAIRS = (
    ("prefer", "shared"),
    ("prefer", "own"),
    ("prefer", "c_shared"),
    ("shared", "own"),
    ("shared", "shared_open"),
    ("own", "one"),
    ("shared", "c_shared"),
)


@dataclass
class Group:
    """Retain the denominator including all short responses."""

    n: int = 0
    real: int = 0
    stats: dict[str, Tally] = field(default_factory=lambda: defaultdict(Tally))
    pairs: dict[tuple[str, str], Comparison] = field(
        default_factory=lambda: defaultdict(Comparison)
    )

    def add(self, t: Trial, a: Options, *, details: bool) -> None:
        """Compare all methods on the unrestricted and overlap-clean prompts."""
        self.n += 1
        self.real += 0 not in t.answer
        for name, m in a.items():
            if details or name in {"whole", "prefer", "shared", "c_shared", "own"}:
                self.stats[name].add(t, m)
        if details:
            for i, j in PAIRS:
                self.pairs[(i, j)].add(t, a[i], a[j])

    def show(self, k: str) -> None:
        """Print all paired scores without rounding."""
        print(k, self.n, self.real)
        for name, c in self.stats.items():
            print(name, *c.values())
        for (i, j), p in self.pairs.items():
            print(i, j, p.both, p.different, p.left, p.right, p.both_left, p.both_right)


def groups(t: Trial) -> Iterator[str]:
    """Compare methods when the final anchor is identical, and when it differs."""
    yield "all"
    if t.clear:
        yield "clear"
    if t.fixed["width"] == t.data["c"]:
        yield "same_end"
    else:
        yield "longer"
    if int(t.data["w"]) == 1:
        yield "one_width"
    else:
        yield "many_width"


def run(split: str) -> None:
    """Score complete panels and record every disagreement in their paired counts."""
    by_group: dict[str, Group] = defaultdict(Group)
    cases = trials(split, load(split))
    results = records(OUTPUT / f"{split}.tsv")
    proof = records(SIMPLE / f"{split}.evidence")
    for t, d, e in zip(cases, results, proof, strict=True):
        proposals = options(t, d, e)
        for group in groups(t):
            by_group[group].add(t, proposals, details=group in {"all", "clear"})
    print("method one full six selected changed gained lost pages_gained pages_lost")
    print("left right both different left_hits right_hits both_left both_right")
    for name, g in by_group.items():
        g.show(name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
