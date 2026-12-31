"""Continue an arbitrary opening from the original voters and from a fresh lookup."""

from __future__ import annotations

import argparse
import sys
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.live.engine import Reader, numbers, short
from ai.training.prose.opening.following.carry.write import Votes, choose
from ai.training.prose.opening.following.replay import Ballots, Query
from ai.training.prose.opening.ledger import DATA, FRAME

if TYPE_CHECKING:
    from ai.training.prose.opening.following.carry.write import Record
    from ai.training.prose.opening.following.replay import Ballot
    from ai.training.prose.opening.ledger import Tokens


class Second(NamedTuple):
    """The original proposals still supporting this particular first block."""

    proposed: Record
    literal: Tokens
    restart: Tokens
    restarted_by: str


class Output(NamedTuple):
    """All prompts get a first decision, only nonterminal returns get another."""

    block: Tokens
    voted: Tokens
    second: Second | None


def continue_vote(b: Ballots, vote: Ballot, p: Tokens, width: int, g: int) -> Votes:
    """Continue an initial vote from its surviving sites at the Y-adjusted offset."""
    votes = Votes(width)
    for i in vote.supporters:
        y = b.matrix.site(i)
        row = b.train.row(y.row)
        resume = y.cut + g + y.width - width
        votes.add(i, tuple(row[: y.width]), tuple(row[resume : resume + 30]))
    if vote.output(p[:width]) != p[-g:][:6]:
        raise ValueError("Different initial positions")
    return votes


class Live:
    """Reuse the existing vocabulary, first live writer and both voting procedures."""

    def __init__(self, reader: Reader) -> None:
        """Load training only, keeping no evidence across different prompts."""
        self.reader = reader
        self.data = Ballots(reader.base, DATA / "pilot" if reader.pilot else DATA)
        self.frames: dict[Tokens, int] = {}

    def original(self, p: Tokens, v: Tokens) -> Ballot:
        """Locate the selected minimum frame and verify the entire winning vote."""
        w = v[2]
        key = (*p[w : w + 2], *p[-3:])
        if key not in self.frames:
            frames = FRAME.iter_unpack(self.data.matrix.frames)
            self.frames[key] = next(i for i, f in enumerate(frames) if f[:5] == key)
        q = Query(self.frames[key], w, v[3], v[4], p[w:])
        ballot = self.data.vote(q)
        y = self.data.matrix.site(ballot.vote.index)
        origin = self.data.train.starts[y.row] + y.cut - 1
        if (y.step, ballot.vote.votes, ballot.vote.tie, origin, y.width) != v[
            5:10
        ] or ballot.match[1] != v[1]:
            raise ValueError("Unexpected initial vote")
        return ballot

    def complete(self, p: Tokens) -> Output:
        """Write a whole second block only after a return without End."""
        e = self.reader.inspect(p)
        bits = "".join(str(self.reader.names.letters[i]) for i in p[:5])
        request = f"{e.one.width} {len(p)} {bits} {numbers(p)}"
        v = tuple(map(int, self.reader.opening.ask(request).split()))
        if not v[0]:
            return Output(self.reader.literal(e, "one").reply, v, None)
        block = short(v[10:16])
        width, h = v[2], v[5]
        if h == 6 or 0 in block:
            return Output(block, v, None)
        if h + width > 6:
            block = (*block, *p[6 - h : width])
        prefix = (*p, *block)
        ballot = self.original(p, v)
        votes = continue_vote(self.data, ballot, prefix, width, len(block))
        literal = choose(votes.literal).proposal
        record = votes.select(0, prefix, literal)
        fresh = self.reader.decide(self.reader.inspect(prefix), "opening")
        return Output(block, v, Second(record, literal, fresh.reply, fresh.via))

    def show(self, line: str, *, trace: bool) -> None:
        """Keep the three alternative continuations distinct."""
        names = self.reader.names
        p = names.encode(line)
        out = self.complete(p)
        print("Prompt", names.show(p))
        print("First block", names.show(out.block) or "[abstention]")
        if out.second is None:
            print("No nonterminal return to continue")
            return
        second = out.second
        chosen = second.proposed
        print("Same voters, replacing Y with X", names.show(chosen.replies["carry"]))
        print("Same voters, literal", names.show(second.literal))
        print(
            "Restart via",
            second.restarted_by,
            names.show(second.restart) or "[abstention]",
        )
        if trace:
            v, r = out.voted, chosen.result
            print("Initial X", names.show(p[: v[2]]))
            print("First return at offset", v[5], "with support", v[6])
            print("Sites with a further return", r.candidates)
            print("New vote count", r.votes, "tied" if r.tie else "unique")
            if r.h < 6:
                print("Second return at offset", r.h)
            y = self.data.matrix.site(r.origin)
            next_cut = y.cut + len(out.block) + y.width - v[2]
            origin = self.data.train.starts[y.row] + next_cut - 1
            print("First source", self.reader.sources.locate(v[8]))
            print("Second source", self.reader.sources.locate(origin))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prefix", nargs="*")
    parser.add_argument("--trace", action="store_true")
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    with Reader(pilot=args.pilot) as engine:
        live = Live(engine)
        if args.trace:
            print(
                "Training text adapted from English Wikipedia, CC BY-SA 4.0 "
                "https://creativecommons.org/licenses/by-sa/4.0/"
            )
        for prompt in args.prefix or sys.stdin:
            live.show(prompt, trace=args.trace)
            sys.stdout.flush()
