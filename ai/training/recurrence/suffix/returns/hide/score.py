"""Validate exact restoration of the two-anchor writer and score hiding B."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import mapped
from ai.training.recurrence.ledger import DATA, load, numbers, trials
from ai.training.recurrence.policy import use
from ai.training.recurrence.suffix.returns.hide.write import DEST, Frame, ordered
from ai.training.recurrence.suffix.returns.score import Comparison, Marked, Tally

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.ledger import Seq, Trial


class Ballot(NamedTuple):
    """The population and the complete winner, including the earliest witness."""

    n: int
    pages: int
    returned: int
    votes: int
    tied: int
    site: Seq
    words: Seq

    @classmethod
    def parse(cls, text: str) -> Ballot:
        """Recover a complete ballot, leaving the negative markers intact."""
        a = numbers(text)
        return cls(a[0], a[1], a[2], a[3], a[4], a[5:9], a[9:])

    def apply(self, prompt: Seq, width: int) -> Marked:
        """Replace markers only after taking the complete vote."""
        reply = tuple(x if x >= 0 else prompt[-1 - x] for x in self.words)
        return Marked(reply, width, self.site[-1])

    def selected(self) -> bool:
        """Use the same minimum support and return condition in the two ballots."""
        return self.votes >= 2 and self.site[-1] < 6


def votes(split: str) -> dict[Frame, tuple[Ballot, Ballot]]:
    """Pair the full and hidden votes in file order."""
    order = (f for queries in ordered(split).values() for f in queries)
    data = {}
    with (DEST / f"{split}.tsv").open(encoding="ascii") as source:
        for frame, text in zip(order, source, strict=True):
            direct, other = map(Ballot.parse, text.split("\t"))
            if (
                direct.n > other.n
                or direct.pages > other.pages
                or direct.returned > other.returned
            ):
                raise ValueError("Hiding B removed a training witness")
            data[frame] = direct, other
    return data


def confirm(t: Trial, sites: memoryview[int], replay: Ballot, m: Marked) -> None:
    """Check even the first winning site among tied proposals."""
    v = t.vote("move")
    p = 4 * v.first
    counts = tuple(int(t.data[k]) for k in ("sites", "pages", "repeats"))
    if (
        (replay.n, replay.pages, replay.returned) != counts
        or replay.site != tuple(sites[p : p + 4])
        or (replay.votes, replay.tied) != (v.count, v.tied)
        or replay.selected() != use(v)
        or t.replies["move"] != m.proposal
    ):
        raise ValueError(f"Mismatch at {(t.row, t.cut)}")


type Arm = Marked | None


def strata(t: Trial, first: Arm, other: Arm) -> Iterator[str]:
    """Separate original-width groups and differences in which writers intervene."""
    yield "all"
    if t.clear:
        yield "clear"
    yield "single" if int(t.data["w"]) == 1 else "multiple"
    if first and other:
        yield "both"
    elif first:
        yield "exact_only"
    elif other:
        yield "hidden_only"


def run(split: str) -> None:
    """Score all paired decisions and account for differences in intervention rate."""
    data = votes(split)
    ids: memoryview[int] = memoryview(mapped(DATA / "sites")).cast("I")
    stats: dict[str, Comparison] = defaultdict(Comparison)
    scores: dict[str, Tally] = defaultdict(Tally)
    events: Counter[str] = Counter()
    for t in trials(split, load(split)):
        w, b, c = (int(t.data[k]) for k in ("w", "b", "c"))
        frame = Frame(t.visible[-c:], t.visible[w : w + b], w)
        a, d = data[frame]
        left, right = a.apply(t.visible, w), d.apply(t.visible, w)
        confirm(t, ids, a, left)
        first = left if a.selected() else None
        second = right if d.selected() else None
        scores["whole"].add(t, None)
        scores["exact"].add(t, first)
        scores["hidden"].add(t, second)
        stats["raw"].add(t, left, right)
        for label in strata(t, first, second):
            stats[label].add(t, first, second)
        if 0 not in t.answer:
            events["more_sites"] += d.n > a.n
            events["same_sites"] += d.n == a.n
            events["same_response"] += left.proposal == right.proposal
    print(
        "frames",
        len(data),
        "distinct hidden",
        len({(f.c, len(f.b), f.w) for f in data}),
    )
    print("rule one full six selected changed gained lost pages_gained pages_lost")
    for rule, v in scores.items():
        print(rule, *v.values())
    print("group six_real different exact_correct hidden_correct")
    for group, x in stats.items():
        print(group, x.n, x.different, x.left, x.right)
    print(dict(events))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
