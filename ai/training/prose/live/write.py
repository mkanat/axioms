"""Feed chosen positions back as visible evidence without supplying the author's words."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from ai.training.prose.live.engine import Decision, Evidence, Literal, Reader
    from ai.training.prose.live.names import Words


class Step(NamedTuple):
    """Retain every decision including the first abstention or End."""

    evidence: Evidence
    decision: Decision
    taken: Words


class Draft(NamedTuple):
    """Words exclude the terminal marker. Stop records how the draft ended."""

    words: Words
    stop: str
    steps: list[Step]


class Length(NamedTuple):
    """Stop after limit positions and compare again after each stride."""

    limit: int = 6
    stride: int = 6


DEFAULT = Length()


def write(
    reader: Reader,
    prompt: Words,
    rule: str,
    *,
    earlier: tuple[Words, ...] = (),
    length: Length = DEFAULT,
) -> Draft:
    """Write to the first End, abstention or user limit. Leave loops visible."""
    limit, stride = length
    if limit < 1 or stride not in {1, 6}:
        raise ValueError("Supply a positive limit and a step of 1 or 6")
    steps: list[Step] = []
    written: Words = ()
    stop = "limit"
    while len(written) < limit:
        visible = reader.inspect(prompt + written)
        choice = reader.decide(visible, rule, earlier)
        piece = choice.reply[: min(stride, limit - len(written))]
        steps.append(Step(visible, choice, piece))
        if not piece:
            stop = "abstain"
            break
        if piece[-1] == 0:
            written += piece[:-1]
            stop = "End"
            break
        written += piece
    return Draft(written, stop, steps)


def support(a: Literal) -> str:
    """Describe the matching positions without relying on a page label."""
    unit = "site" if a.sites == 1 else "sites"
    pages = "document" if a.pages == 1 else "documents"
    return f"{a.width} matched, {a.sites} {unit}, {a.pages} {pages}"


def explain(reader: Reader, step: Step) -> dict[str, str | int]:
    """Fetch titles after the draft is complete. All token offsets are zero-based."""
    e, d, piece = step
    show = reader.names.show
    report: dict[str, str | int] = {
        "cut": len(e.prompt),
        "one": support(e.one),
        "three": support(e.three),
        "via": d.via,
        "offered": show(d.reply),
        "taken": show(piece),
    }
    if d.details:
        report["decision"] = d.details
        report["one_whole"] = show(reader.literal(e, "one").reply)
        report["one_column"] = show(reader.literal(e, "one_col").reply)
    if d.origin:
        report["origin"] = d.origin
        report["source"] = reader.sources.locate(d.origin)
        report["donor"] = show(_donor(reader, d.origin))
    return report


def _donor(reader: Reader, origin: int) -> Words:
    """Read the actual winning site's next six, including any earlier End."""
    words = []
    for i in range(origin + 1, origin + 7):
        words.append(reader.text[i])
        if not words[-1]:
            break
    return tuple(words)
