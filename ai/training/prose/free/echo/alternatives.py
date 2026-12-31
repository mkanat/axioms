"""Visit the Combined whole offers in order at the current opening."""

from __future__ import annotations

from functools import cached_property
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.combined.live import selected
from ai.training.prose.free.echo.witness import inspect
from ai.training.prose.history import live as history

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.free.echo.witness import Return, Supplied, Training
    from ai.training.prose.free.questions import Prompt
    from ai.training.prose.live.engine import Decision, Evidence, Reader
    from ai.training.prose.live.names import Words
    from ai.training.prose.live.write import Step

REPEATS = ("signed", "never", "near", "any", "seen", "halves", "literal", "span")
SOURCE = ("observed", "copied", "moved", "origin")
ORIGINAL = "combined6"
POLICIES = (ORIGINAL, *REPEATS, *SOURCE)


class Pick(NamedTuple):
    """The result and evidence when the ordinary choice did not qualify."""

    decision: Decision
    cause: str = ""
    rejected: int = 0
    retained: bool = False


def source_checks(
    reader: Reader, q: Prompt, e: Evidence, d: Decision, steps: list[Step]
) -> set[str]:
    """Return a reason for each use of a generated word or the same origin."""
    if d.via == "confirmed":
        ballot = e.ballots["one"]
        cause = set()
        if ballot[1] + ballot[5] > len(q.prefix):
            cause.add("moved")
        if d.origin and any(step.decision.origin == d.origin for step in steps):
            cause.add("origin")
        return cause
    if d.via == "prefix":
        where = history.complete(
            e.prompt, q.earlier, e.one.width, reader.literal(e, "one").reply, whole=True
        )
        if where.position is None or where.source != "prefix" or d.reply != where.reply:
            raise ValueError("History ballot mismatch")
        if where.position + 1 + len(d.reply) > len(q.prefix):
            return {"copied"}
    return set()


def approved(policy: str, hits: list[Return]) -> bool:
    """Both halves, if used, must pass in at least one source on their own."""
    if policy == "never":
        return not hits
    field = {"signed": "exact", "literal": "exact", "span": "literal"}.get(
        policy, policy
    )
    return all(getattr(r.training, field) or getattr(r.supplied, field) for r in hits)


class Options:
    """A sequence of decisions with its own written and received text kept apart."""

    def __init__(
        self, r: Reader, q: Prompt, t: Training, h: Supplied, written: Words
    ) -> None:
        """Use lazy alternatives because a first choice often passes every check."""
        self.reader = r
        self.q = q
        self.e = r.inspect(q.prefix + written)
        self.t = t
        self.h = h
        self.written = written
        self.default = r.literal(self.e, "short_one" if r.pilot else selected()["six"])
        self.facts: dict[Words, list[Return]] = {}
        self.original = r.decide(self.e, "combined", q.earlier)

    def _offers(self) -> Iterator[Decision]:
        if not self.default.reply or self.default.reply[0]:
            one = self.reader.literal(self.e, "one").reply
            both = self.reader.literal(self.e, "one_col").reply == one
            for name, active in (
                ("confirmed", True),
                ("history", True),
                ("opening", not self.q.earlier),
                ("J-rest", both),
                ("joint", True),
                ("J-both", both),
            ):
                if active:
                    alt = self.reader.decide(self.e, name, self.q.earlier)
                    if (
                        name == "history"
                        and len(self.e.prompt) >= 6
                        and alt.reply == self.e.prompt[-6:]
                    ):
                        continue
                    if alt.reply and alt.reply != one:
                        yield alt
        if self.default.reply:
            yield self.default

    @cached_property
    def alternatives(self) -> list[Decision]:
        """Verify the first choice before allowing a later one to replace it."""
        sequence = list(self._offers())
        if not sequence or sequence[0] != self.original:
            raise ValueError((self.original, sequence))
        return sequence[1:]

    def returns(self, d: Decision) -> list[Return]:
        """Look at the new sixes, including ones spanning two steps."""
        if d.reply not in self.facts:
            real = d.reply[:-1] if d.reply and not d.reply[-1] else d.reply
            self.facts[d.reply] = inspect(
                self.t, self.h, self.written + real, len(self.written)
            )
        return self.facts[d.reply]

    def reason(self, policy: str, d: Decision, steps: list[Step]) -> str:
        """Report the proposed step that would require evidence."""
        if policy in SOURCE:
            flags = source_checks(self.reader, self.q, self.e, d, steps)
            if policy != "observed":
                return policy if policy in flags else ""
            return "+".join(sorted(flags))
        if policy in REPEATS:
            return "" if approved(policy, self.returns(d)) else policy
        raise ValueError(policy)

    def choose(self, policy: str, steps: list[Step]) -> Pick:
        """Find the next qualifying offer. Keep writing if none qualify."""
        d = self.original
        if not self.written or not d.reply or policy == ORIGINAL:
            return Pick(d)
        reason = self.reason(policy, d, steps)
        if not reason:
            return Pick(d)
        if policy == "literal":
            return Pick(
                self.default if self.default.reply else d,
                reason,
                1,
                retained=not self.default.reply,
            )
        for n, other in enumerate(self.alternatives, 1):
            if not self.reason(policy, other, steps):
                return Pick(other, reason, n)
        return Pick(d, reason, len(self.alternatives) + 1, retained=True)
