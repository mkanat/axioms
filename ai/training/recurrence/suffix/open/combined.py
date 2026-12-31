"""Complete an arbitrary opening by trying Prefer, then Own, then Whole."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.recurrence import demo
from ai.training.recurrence.ledger import Vote, numbers
from ai.training.recurrence.openings import Vocab
from ai.training.recurrence.policy import use
from ai.training.recurrence.suffix.open.score import parse
from ai.training.recurrence.suffix.open.show import decisions
from ai.training.recurrence.suffix.write import INDEX

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.recurrence.ledger import Seq


class Choice(NamedTuple):
    """One whole reply and any evidence for transferring positions from Start."""

    words: Seq
    rule: str
    width: int = 0
    step: int = 6
    votes: int = 0


def primary(t: demo.Response) -> Choice | None:
    """Check the actual winning vote even if the output spelling equals Whole."""
    d = t.movement
    if d:
        vote = Vote(*numbers(d["move_vote"]))
        if use(vote):
            return Choice(t.result, "Prefer", int(d["w"]), vote.step, vote.count)
    return None


def complete(v: Vocab, lines: list[list[int]]) -> list[Choice]:
    """Ask Own only for the prompts where Prefer fell back to a literal vote."""
    proposals = demo.complete(v, lines)
    selected = {}
    openings = []
    whole = []
    for i, (line, reply) in enumerate(zip(lines, proposals, strict=True)):
        if int(reply.ordinary["row"]) != i:
            raise ValueError("Wrong prompt order")
        chosen = primary(reply)
        if chosen:
            selected[i] = chosen
            continue
        openings.append(tuple(line))
        whole.append(reply.ordinary)
        selected[i] = Choice(reply.result, "Whole" if reply.result else "Abstain")
    if openings:
        for i, d in decisions(openings, v, whole).items():
            if own := parse(d["own"]):
                m = own.marker
                selected[i] = Choice(
                    m.proposal, "Own", m.width, m.step, own.original[1]
                )
    return [selected[i] for i in range(len(lines))]


def show(prompts: Sequence[str]) -> None:
    """Use the source tokenization and display End explicitly."""
    v = Vocab(INDEX)
    lines = [v.encode(tokenize(p)) for p in prompts]
    for prompt, c in zip(prompts, complete(v, lines), strict=True):
        print(prompt)
        print(c.rule, demo.text(v, c.words))
        if c.width:
            print(
                "  Opening width",
                c.width,
                "at offset",
                c.step,
                "with",
                c.votes,
                "votes",
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text", nargs="+")
    show(parser.parse_args().text)
