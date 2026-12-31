"""Reopen the prefix after a proposed repeat. Keep each writer on its own words."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.free.metrics import LIMIT, Result

if TYPE_CHECKING:
    from ai.training.prose.free.echo.witness import Training
    from ai.training.prose.free.questions import Prompt
    from ai.training.prose.live.engine import Decision, Reader
    from ai.training.prose.live.names import Words

METHODS = ("three", "once", "received", "repeat", "six")


class Site(NamedTuple):
    """The first G starts at zero-based position pos of the current prompt."""

    pos: int
    d: int
    span: Words

    @property
    def suffix(self) -> Words:
        """Supply the final three words of the earlier G."""
        return self.span[-3:]


def nearest(prefix: Words, supplied: int) -> Site | None:
    """Require a disjoint occurrence of G, ending within the specified input."""
    j = len(prefix) - 3
    for d in range(6, min(j, 30) + 1):
        i = j - d
        if i + 6 <= supplied and prefix[i : i + 3] == prefix[j:]:
            return Site(i, d, prefix[i:j] + prefix[i : i + 6])
    return None


class Step(NamedTuple):
    """Every comparison includes the support for its elected proposal."""

    offset: int
    via: str
    d: int
    generated: bool
    exact: bool
    before: Words
    after: Words


class Path(NamedTuple):
    """A list of decisions including the one that stopped the draft."""

    result: Result
    steps: list[Step]


class Turn(NamedTuple):
    """Separate the original cut from the number of generated positions."""

    method: str
    offset: int
    cut: int


def take(
    turn: Turn,
    offer: Decision,
    site: Site | None,
    t: Training,
) -> Step:
    """Allow a proposal at most through End. Preserve the ordinary immediate End."""
    method, offset, cut = turn
    via = offer.via
    ordinary = offer.reply[: 6 if method == "six" else 3]
    if method in {"three", "six"} or (method == "once" and offset) or not site:
        return Step(
            offset,
            via,
            0,
            generated=False,
            exact=False,
            before=ordinary,
            after=ordinary,
        )
    exact = t.test(site.span).exact
    use = exact and ordinary[:1] != (0,)
    return Step(
        offset,
        via,
        site.d,
        site.pos + 6 > cut,
        exact,
        ordinary,
        site.suffix if use else ordinary,
    )


def generate(reader: Reader, t: Training, q: Prompt) -> dict[str, Path]:
    """Align afresh on each generated prefix. Never use the author's answer."""
    logs = {k: list[Step]() for k in METHODS}
    output: dict[str, Path] = {}
    pending: list[dict[Words, list[str]]] = [defaultdict(list) for _ in range(LIMIT)]
    pending[0][()] = list(METHODS)
    for offset, states in enumerate(pending):
        for body, policies in states.items():
            visible = q.prefix + body
            e = reader.inspect(visible)
            ordinary = reader.decide(e, "combined", q.earlier)
            unrestricted = nearest(visible, len(visible))
            received = nearest(visible, len(q.prefix))
            for k in policies:
                candidate = received if k == "received" else unrestricted
                step = take(Turn(k, offset, len(q.prefix)), ordinary, candidate, t)
                logs[k].append(step)
                reply = step.after
                if not reply:
                    result = Result(body, "abstain")
                elif reply[-1] == 0:
                    result = Result(body + reply[:-1], "End")
                elif offset + len(reply) == LIMIT:
                    result = Result(body + reply, "limit")
                else:
                    pending[offset + len(reply)][body + reply].append(k)
                    continue
                output[k] = Path(result, logs[k])
        states.clear()
    if output.keys() != logs.keys():
        raise ValueError("Unfinished draft")
    return output
