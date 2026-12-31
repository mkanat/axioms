"""Write the next short paragraph and propose the opening of its longer follower."""

from __future__ import annotations

import argparse
import mmap
from bisect import bisect_left
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.heading.validation import WORK

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

type Words = tuple[str, ...]
type Group = tuple[int, int]
type Cells = tuple[int, ...]
UNKNOWN, END, START, LATER = 0, 1, 2, 3
DIRECT, RETURN, ORDINAL = 0, 1, 2
LINE, RESTRICTED, REVERSED, ONE, THREE, MOVE_ONE, MOVE_THREE = range(7)
WIDTH = 27
LEAD = 32
MINIMUM = 16


class Vote(NamedTuple):
    """A proposed symbol together with its witnesses and number of openings."""

    code: int
    votes: int
    openings: int
    cue: int

    def rank(self) -> tuple[float, int, int]:
        """Choose the largest share, then more opportunities, then the first cue."""
        return self.votes / max(self.openings, 1), self.openings, -self.cue


def best(column: Cells, kind: int) -> Vote:
    """Count unavailable spellings in the denominator for a real continuation."""
    n = column[1] if kind == REVERSED else column[1] - column[2]
    return Vote(column[3 + 2 * kind], column[4 + 2 * kind], n, column[0])


def decide(column: Cells) -> Vote:
    """Let the current alignment decide whether there is another pair."""
    n, end = column[1:3]
    return Vote(END if 2 * end >= n else START, max(end, n - end), n, column[0])


def compete(column: Cells) -> Vote:
    """Count End alongside each individual spelling."""
    code, votes = column[3:5]
    if column[2] >= votes:
        code, votes = END, column[2]
    return Vote(code, votes, column[1], column[0])


def both(column: Cells, kind: int) -> Vote:
    """Count observations supporting both parts of a continuation."""
    at = 17 if kind == THREE else 22
    return Vote(column[at + 2], column[at + 4], column[1] - column[2], column[0])


class Aligned(NamedTuple):
    """A base origin and other columns with that same origin and a lead cue."""

    base: Cells
    matched: tuple[Cells, ...]

    def choose(self, kind: int, minimum: int = MINIMUM) -> Vote:
        """Try the most consistent repeated alignment and otherwise stay at base."""
        return max(
            (
                v
                for row in self.matched
                if row[1] >= minimum
                and (v := best(row, kind)).openings >= minimum
                and v.code
            ),
            key=Vote.rank,
            default=best(self.base, kind),
        )

    def find(self, cue: int) -> Cells:
        """Retrieve the exact column that made the decision."""
        if not cue:
            return self.base
        return next(row for row in self.matched if row[0] == cue)

    def simultaneous(self, kind: int) -> Vote:
        """Choose the line and body as a single Collection."""
        return max(
            (
                v
                for row in self.matched
                if row[1] >= MINIMUM
                and (v := both(row, kind)).openings >= MINIMUM
                and v.code
            ),
            key=Vote.rank,
            default=both(self.base, kind),
        )

    def compete(self) -> Vote:
        """Allow End to beat every separate spelling."""
        return max(
            (compete(row) for row in self.matched if row[1] >= MINIMUM),
            key=Vote.rank,
            default=compete(self.base),
        )

    def stop(self) -> Vote:
        """Rank decisions by the same rule as proposed spellings."""
        return max(
            (decide(row) for row in self.matched if row[1] >= MINIMUM),
            key=Vote.rank,
            default=decide(self.base),
        )


def substitute(form: str, lead: Words) -> str:
    """Move each indicated Mass by its recorded position relative to Start."""
    output: list[str] = []
    for word in form.split():
        if word.startswith("="):
            output.append(word[1:])
        elif word.startswith("@"):
            position = int(word[1:])
            if not 0 <= position < len(lead):
                return ""
            output.append(lead[position])
        else:
            raise ValueError("Unknown movement")
    return " ".join(output)


def vocabulary(path: Path) -> list[str]:
    """Read text by ID in decreasing order of observed support."""
    words = ["", "", "", ""]
    with path.open(encoding="utf-8") as f:
        for row in f:
            i, _, word = row.rstrip("\n").split("\t")
            if int(i) != len(words):
                raise ValueError("Incorrect spelling order")
            words.append(word)
    return words


class Opening(NamedTuple):
    """Everything available for this continuation."""

    lead: Words
    cues: tuple[int, ...]
    prior: int
    depth: int


class Reply(NamedTuple):
    """Proposed words with the observations for a trace."""

    heading: str
    rule: Vote
    body: str
    trigger: Vote
    stop: Vote


class Writer:
    """Align at the article level and then inside the inferred pair."""

    def __init__(self, folder: Path = WORK) -> None:
        """Open training evidence only."""
        self.heads = vocabulary(folder / "heads.tsv")
        self.codes = {h: i for i, h in enumerate(self.heads) if h}
        self.cues = vocabulary(folder / "cues.tsv")
        self.cue_ids = {w: i for i, w in enumerate(self.cues) if w}
        self.body = [vocabulary(folder / f"body{i}.tsv") for i in range(4)]
        with (folder / "counts").open("rb") as f:
            self.data: memoryview[int] = memoryview(
                mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
            ).cast("I")
        self.labels = self.data[::WIDTH]
        self.blocks: dict[Group, tuple[int, int]] = {}
        pos = 0
        with (folder / "blocks.tsv").open(encoding="utf-8") as f:
            for row in f:
                mode, x, a, b = map(int, row.split())
                if pos != a or b <= a or self.labels[a]:
                    raise ValueError("Misaligned matrix")
                self.blocks[(mode, x)] = a, b
                pos = b
        if pos * WIDTH != len(self.data):
            raise ValueError("Incomplete matrix")

    def row(self, i: int) -> Cells:
        """Return one column's counts."""
        return tuple(self.data[i * WIDTH : (i + 1) * WIDTH])

    def align(self, mode: int, x: int, cues: Sequence[int] = ()) -> Aligned:
        """Keep the direct column and all observed cue combinations."""
        a, b = self.blocks[(mode, x)]
        matched: list[Cells] = []
        if b > a + 1:
            for c in cues:
                i = bisect_left(self.labels, c, a + 1, b)
                if i < b and self.labels[i] == c:
                    matched.append(self.row(i))
        return Aligned(self.row(a), tuple(matched))

    def origins(self, words: Words) -> tuple[int, ...]:
        """Use only whole two-word Collections observed on enough pages."""
        return tuple(
            sorted(
                {
                    code
                    for i, w in enumerate(words[1:], 1)
                    if (code := self.cue_ids.get(words[i - 1] + " " + w))
                }
            )
        )

    def context(self, lead: str, previous: Sequence[str]) -> Opening:
        """Encode only the article opening and the headings supplied so far."""
        words = tuple(lead.split()[:LEAD])
        prior = self.codes.get(previous[-1], UNKNOWN) if previous else START
        return Opening(words, self.origins(words), prior, len(previous))

    def direct(self, prompt: Opening) -> Aligned:
        """Use the previous Mass or pool all later places if unknown."""
        return self.align(DIRECT, prompt.prior or LATER, prompt.cues)

    def returned(self, h: int, prompt: Opening, default: Aligned) -> Aligned:
        """Take the new spelling as the origin of the next paragraph."""
        if not h:
            return default
        return self.align(RETURN, h, prompt.cues)

    def phrase(self, kind: int, vote: Vote, lead: Words) -> str:
        """Render either a literal observed spelling or one with a changed origin."""
        form = self.body[kind - ONE][vote.code]
        return substitute(form, lead) if kind in {MOVE_ONE, MOVE_THREE} else form

    def collection(
        self, prompt: Opening, x: Aligned, kind: int, *, hold: bool
    ) -> Reply:
        """Keep all observed origins, optionally holding the proposed heading fixed."""
        vote = x.choose(LINE) if hold else x.simultaneous(kind)
        column = x.find(vote.cue)
        at = 17 if kind == THREE else 22
        if hold:
            follow = Vote(column[at], column[at + 1], vote.votes, vote.cue)
        else:
            follow = vote._replace(code=column[at + 3])
        return Reply(
            self.heads[vote.code],
            vote,
            self.phrase(kind, follow, prompt.lead),
            follow,
            x.stop(),
        )

    def complete(self, prompt: Opening) -> Reply:
        """Offer a complete line and a three-token continuation, even if End wins."""
        source = self.direct(prompt)
        rule = source.choose(LINE)
        target = self.returned(rule.code, prompt, source)
        trigger = target.choose(MOVE_THREE)
        body = self.phrase(MOVE_THREE, trigger, prompt.lead)
        return Reply(self.heads[rule.code], rule, body, trigger, source.stop())

    def explain(self, prompt: Opening) -> None:
        """Display the actual cues and their support before attempting the next step."""
        a = self.complete(prompt)
        print("Prior headings", prompt.depth, self.heads[prompt.prior])
        print("Stop", a.stop.code == END, "by", self.cues[a.stop.cue], a.stop)
        print("If continuing", a.heading, "by", self.cues[a.rule.cue], a.rule)
        print("Opening", a.body, "by", self.cues[a.trigger.cue], a.trigger)
        print("Positions", self.body[3][a.trigger.code])
        x = self.direct(prompt)
        for hold in (True, False):
            item = self.collection(prompt, x, MOVE_THREE, hold=hold)
            print(
                "Same source" if hold else "Choose both",
                item.heading,
                item.body,
                item.trigger,
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lead")
    parser.add_argument("earlier", nargs="*")
    parser.add_argument("--steps", type=int, default=1)
    args = parser.parse_args()
    writer = Writer()
    heading = list(map(tokenize, args.earlier))
    for _ in range(args.steps):
        query = writer.context(tokenize(args.lead), heading)
        writer.explain(query)
        answer = writer.complete(query)
        if answer.stop.code == END or not answer.heading:
            break
        heading.append(answer.heading)
