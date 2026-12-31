"""Ask the live reader again at a fixed or jointly supported position."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ai.training.prose.live.write import Draft, Length, Step, write

if TYPE_CHECKING:
    from ai.training.prose.live.names import Words
    from ai.training.prose.opening.interior.live.reader import Interior

MODES = ("1", "2", "3", "6", "shared", "past", "near", "block")
COMPARE = ("pair", "prefix")
FIXED = ("one", "one_col", "edge", "opening_col", "both_tie", "common")
RULES = (*COMPARE, *FIXED)


def take(mode: str, depth: int) -> int:
    """Use only the length of the matched prefix when deciding when to stop."""
    if mode not in MODES or not 0 <= depth <= 6:
        raise ValueError("Invalid stride or unsupported depth")
    if mode.isdigit():
        return int(mode)
    if mode == "block":
        return depth or 6
    if mode == "past":
        return min(6, depth + 1)
    if mode == "near":
        return max(1, depth - 1)
    return max(1, depth)


def generate(
    reader: Interior, prompt: Words, rule: str, mode: str, limit: int
) -> Draft:
    """Write the requested positions, including off-reference branches."""
    if mode in {"1", "6"}:
        return write(reader, prompt, rule, length=Length(limit, int(mode)))
    if limit < 1 or (not mode.isdigit() and rule not in COMPARE):
        raise ValueError("Need a positive limit and a rule with a support length")
    steps: list[Step] = []
    written: Words = ()
    while len(written) < limit:
        visible = reader.inspect(prompt + written)
        decision, k = reader.choose(visible, rule)
        piece = decision.reply[: min(take(mode, k), limit - len(written))]
        steps.append(Step(visible, decision, piece))
        if not piece:
            return Draft(written, "abstain", steps)
        if not piece[-1]:
            return Draft(written + piece[:-1], "End", steps)
        written += piece
    return Draft(written, "limit", steps)
