"""Judge two candidate answers by independently trying to recreate the question."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from ai.training.inquiries.data import fold
from ai.training.inquiries.reciprocal.ask import CORE
from ai.training.inquiries.reciprocal.axis import Origin

if TYPE_CHECKING:
    from ai.training.inquiries.data import Prompt, Words
    from ai.training.inquiries.reciprocal.ask import Questioner


class Trial(NamedTuple):
    """The supplied candidate, first occurrence and number of positions recovered."""

    answer: Words
    begin: int
    exact: dict[str, tuple[bool, ...]]
    counts: dict[str, int]


def until_miss(correct: tuple[bool, ...], offset: int) -> int:
    """Measure the exact run of freely chosen positions including a successful End."""
    for i in range(offset, len(correct)):
        if not correct[i]:
            return i - offset
    return max(0, len(correct) - offset)


def examine(r: Questioner, prompt: Prompt, answer: Words) -> Trial:
    """Use only q[:k] to guess q[k], then allow that check to judge the proposed answer."""
    p, q = prompt
    a = Origin.around(p, answer)
    outcomes: dict[str, list[bool]] = {k: [] for k in CORE}
    masses = fold(q)
    width = 0
    for x, v in zip((*masses, ""), r.lookup(a, q, sweep=True), strict=True):
        choices = r.choices(a, v)
        width += v.mapped.width
        for tag, proposal in choices.items():
            outcomes[tag].append(proposal is not None and proposal.casefold() == x)
    exact = {k: tuple(flags) for k, flags in outcomes.items()}
    counts = {k: sum(flags) for k, flags in exact.items()}
    counts["real"] = sum(exact["supply"][:-1])
    for h in (1, 3):
        counts[f"free{h}"] = until_miss(exact["supply"], h)
    counts["width"] = width
    for d in (4, 8, 24):
        counts[f"within{d}"] = sum(
            any(-d <= z <= d for z in a.sites.get(x, ())) for x in masses
        )
    counts["long"] = len(answer)
    counts["short"] = -len(answer)
    counts["left"] = -a.begin
    return Trial(answer, a.begin, exact, counts)


def choose(old: Trial, other: Trial) -> dict[str, Words]:
    """Prefer the runner-up only on a strict increase. Never add or remove silence."""
    x, y = old.answer, other.answer
    allowed = bool(x and y)
    out = {"original": x, "alternative": y if allowed else x}
    for tag, before in old.counts.items():
        out["reciprocal" if tag == "supply" else tag] = (
            y if allowed and other.counts[tag] > before else x
        )
    if out["spelling"] != x:
        raise ValueError("Spelling-only votes must be independent of the answer")
    out["two"] = (
        y if allowed and other.counts["supply"] >= old.counts["supply"] + 2 else x
    )
    return out
