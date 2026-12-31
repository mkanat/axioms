"""Write a new ending by preserving a shorter one and expanding an interval."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING, NamedTuple

from ai.training.beyond.run import Writer
from ai.training.completion.exchange import closing, join, opening, origins, select
from ai.training.corpus.encyclopedia import tokenize
from ai.training.insertion.bases import Scorer, candidates, cues
from ai.training.insertion.expand import choose, options

if TYPE_CHECKING:
    from ai.training.insertion.bases import Selection, Words
    from ai.training.insertion.expand import Change, Test

LIMIT = 16
METHODS = ("inside", "base", "direct", "near", "shifted", "period", "early")


class Trace(NamedTuple):
    """Positions in the shared index, plus a readable rendering of the answer."""

    ending: str
    source: int
    cue: int = -1
    chosen: int = 0
    first: int = -1
    second: int = -1
    repeated: int = -1
    depth: int = 0
    start: int = 0
    size: int = 0
    donor: int = -1
    books: int = 0
    support: int = 0
    filled: int = -1
    empty: int = -1

    @classmethod
    def short(cls, w: Writer, s: Selection, depth: int) -> Trace:
        """Record the base and two books showing the position of a new Mass."""
        return cls(
            w.display(s.base.body),
            s.base.pos,
            s.cue,
            s.slot,
            s.sites[0],
            s.sites[1],
            s.repeated,
            depth,
        )

    def expand(self, w: Writer, body: Words, change: Change) -> Trace:
        """Add the second source without changing any word of the original."""
        return self._replace(
            ending=w.display(change.apply(body)),
            start=change.slot,
            size=len(change.added),
            donor=change.pos,
            books=change.books,
        )


type Result = dict[str, Trace]


def earlier(w: Writer, prompt: Words) -> Trace | None:
    """Replay the earlier two-piece join without changing its ranking or lengths."""
    p = list(prompt)
    t = w.table
    left, _ = opening(t, p)
    right = closing(t, origins(t, p[:-4])[:2])
    old = select(t, join(t, p, left, right, method="early"))
    if old:
        return Trace(
            w.display(old.words), old.first, start=old.overlap, donor=old.second
        )
    return None


class Search:
    """Retain the same candidate list for each use of the earlier positions."""

    def __init__(self, w: Writer, prompt: Words) -> None:
        """Restrict repeated distinctive words using the actual prompt throughout."""
        self.writer = w
        self.prompt = prompt
        self.blocked = {x for x in prompt if 0 < w.table.frequency(x) <= 1_500_000}
        pool = candidates(w, prompt, self.blocked)
        self.scorer = Scorer(w, prompt, pool, {})
        self.tried: dict[tuple[int, int, bool], tuple[Test, Change] | None] = {}

    def attempt(self, s: Selection, *, terminal: bool) -> tuple[Test, Change] | None:
        """Reuse a calculation when two methods propose the same conditions."""
        key = s.base.pos, s.slot, terminal
        if key not in self.tried:
            possible = options(
                self.writer, self.prompt[-1], s, self.blocked, terminal=terminal
            )
            self.tried[key] = choose(self.writer, s.base, possible, terminal=terminal)
        return self.tried[key]

    def construct(self, ordered: list[Selection], method: str) -> Result:
        """Take the first base with a qualifying expansion."""
        w = self.writer
        for depth, s in enumerate(ordered[:LIMIT], 1):
            result = self.attempt(s, terminal=method == "period")
            if result is None:
                continue
            best, direct = result
            base = Trace.short(w, s, depth)
            trace = base.expand(w, s.base.body, best.change)._replace(
                support=best.count, filled=best.filled, empty=best.empty
            )
            if method == "inside":
                return {
                    method: trace,
                    "base": base,
                    "direct": base.expand(w, s.base.body, direct),
                }
            return {method: trace}
        return {}

    def write(self, other: Words | None = None) -> tuple[Result, dict[str, int]]:
        """Use displaced origins only for the control, after choosing the main ending."""
        table = self.writer.table
        actual = cues(table, self.prompt)
        votes = self.scorer.evidence(actual)
        main = self.scorer.ordered(actual, votes, positioned=True)
        result = self.construct(main, "inside")
        counts = {"bases": len(self.scorer.pool), "positioned": len(main)}
        if other is not None:
            near = self.scorer.ordered(actual, votes, positioned=False)
            result.update(self.construct(near, "near"))
            result.update(self.construct(main, "period"))
            displaced = cues(table, other)
            shifted = self.scorer.ordered(
                displaced, self.scorer.evidence(displaced), positioned=True
            )
            result.update(self.construct(shifted, "shifted"))
            counts.update(near=len(near), shifted=len(shifted))
            previous = earlier(self.writer, self.prompt)
            if previous:
                result["early"] = previous
        return result, counts


def generate(
    w: Writer, prompt: str, other: str | None = None
) -> tuple[Result, dict[str, int]]:
    """Tokenize an opening, with an optional second text for the control only."""
    p = tuple(w.table.encode(tokenize(prompt).split()))
    q = tuple(w.table.encode(tokenize(other).split())) if other else None
    if not p:
        raise ValueError("Supply an opening")
    return Search(w, p).write(q)


def show(w: Writer, prompt: str) -> None:
    """Explain the new ending with the unmodified source reading and witnesses."""
    result, counts = generate(w, prompt)
    print(prompt)
    if "inside" not in result:
        print("No qualifying ending.", counts)
        return
    a = result["inside"]
    new = a.ending.split()[a.start : a.start + a.size]
    print("Short ending", result["base"].ending)
    print("Added", " ".join(new))
    print("New ending", a.ending)
    print(
        "Earlier word", w.table.words[a.cue], "supports", a.ending.split()[a.chosen - 1]
    )
    print(a)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prompt", nargs="+")
    args = parser.parse_args()
    writer = Writer.open()
    for line in args.prompt:
        show(writer, line)
