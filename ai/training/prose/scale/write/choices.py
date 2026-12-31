"""Keep the same positional decisions across training collections."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING, NamedTuple, override

from ai.training.prose.free.continue_text import Writer
from ai.training.prose.live.engine import Decision, Literal, Reader
from ai.training.prose.live.write import Draft, Step
from ai.training.prose.scale.write.ledger import Position

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.free.questions import Prompt
    from ai.training.prose.live.engine import Evidence
    from ai.training.prose.live.names import Words


DIRECT = tuple(
    rule + suffix
    for suffix in ("", "_col")
    for rule in (
        "one",
        "short_one",
        "confirmed",
        "history",
        "text",
        "no_history",
        "no_confirmed",
        "alone",
    )
)
LITERAL = ("one", "one_col")
FREE = (
    Writer("text6", "text", 6),
    Writer("literal6", "short_one", 6),
    Writer("confirmed6", "confirmed", 6),
    Writer("history6", "history", 6),
    Writer("alone6", "text", 6, omit_previous=True),
    Writer("text1", "text_col", 1),
    Writer("literal1", "short_one_col", 1),
    Writer("whole1", "text", 1),
    Writer("column6", "text_col", 6),
)
OMISSIONS = {
    "no_history": frozenset({"history", "J-rest", "J-both"}),
    "no_confirmed": frozenset({"confirmed"}),
}


class Decisions(Reader):
    """Expose one intervention at a time to the unmodified plain text rule."""

    def __init__(self, *, prepared: Path) -> None:
        """Share the source of evidence across related decisions."""
        super().__init__(prepared=prepared)
        self.skip: frozenset[str] = frozenset()
        self.choices: dict[str, Decision] = {}
        self.current_opening: Evidence | None = None
        self.previous: tuple[Words, ...] = ()

    @override
    def decide(
        self, e: Evidence, rule: str, earlier: tuple[Words, ...] = ()
    ) -> Decision:
        """Suppress a designated change by returning the original One ballot."""
        family = rule.removesuffix("_col")
        suffix = rule[len(family) :]
        if family == "alone":
            return super().decide(e, "text" + suffix, ())
        if family in OMISSIONS:
            if self.skip:
                raise ValueError("Cannot nest omission trials")
            self.skip = OMISSIONS[family]
            try:
                return super().decide(e, "text" + suffix, earlier)
            finally:
                self.skip = frozenset()
        if family in self.skip:
            # J-rest and J-both compare One column to One column. The whole
            # writer calls them only when this is also the One whole choice.
            alternative = (
                "one_col" if family in {"J-rest", "J-both"} else "one" + suffix
            )
            return self.literal(e, alternative)
        if family == "text":
            return super().decide(e, rule, earlier)
        if self.current_opening is not e or self.previous is not earlier:
            self.choices.clear()
            self.current_opening = e
            self.previous = earlier
        if rule not in self.choices:
            self.choices[rule] = super().decide(e, rule, earlier)
        return self.choices[rule]


class Issued(NamedTuple):
    """One common opening and every six-position reply made at it."""

    evidence: Evidence
    answers: dict[str, Decision]


def issue(r: Decisions, q: Prompt) -> Issued:
    """Give the writer only the earlier rows and the current visible prefix."""
    e = r.inspect(q.prefix)
    return Issued(e, {rule: r.decide(e, rule, q.earlier) for rule in DIRECT})


def fixed(r: Reader, e: Evidence, width: int) -> Issued:
    """Count in this corpus at exactly a width observed in a smaller corpus."""
    if width < 0 or width > e.one.width:
        raise ValueError("Width decreased under inclusion")
    if not width:
        zero = replace(e, one=Literal(0, 0, 0, 0, 0, 0, 0, 0))
        return Issued(zero, {k: Decision((), "abstain") for k in LITERAL})
    limited = e if width == e.one.width else r.inspect(e.prompt[-width:])
    if limited.one.width != width:
        raise ValueError("Truncated ending has different width")
    return Issued(limited, {rule: r.literal(limited, rule) for rule in LITERAL})


def placement(r: Reader, n: int, e: Evidence) -> Position:
    """Count occurrences of missing spellings only after making the decision."""

    def missing(x: int) -> bool:
        return x + 1 >= len(r.counts) or r.counts[x + 1] == r.counts[x]

    a = e.one
    return Position(
        n,
        a.width,
        a.sites,
        a.pages,
        a.votes,
        a.first_votes,
        a.flags,
        sum(missing(x) for x in e.prompt),
        int(missing(e.prompt[-1])),
    )


def direct(e: Evidence, d: Decision) -> Draft:
    """Distinguish End and abstention, keeping the exact ballot."""
    if not d.reply:
        return Draft((), "abstain", [Step(e, d, ())])
    if not d.reply[-1]:
        return Draft(d.reply[:-1], "End", [Step(e, d, d.reply)])
    if len(d.reply) != 6:
        raise ValueError(d)
    return Draft(d.reply, "limit", [Step(e, d, d.reply)])
