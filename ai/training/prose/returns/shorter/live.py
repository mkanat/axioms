"""Offer a shorter-origin addition to the live One support decision."""

from __future__ import annotations

from functools import cached_property
from typing import TYPE_CHECKING

from ai.training.prose.run import compile_program

if TYPE_CHECKING:
    from contextlib import ExitStack
    from pathlib import Path

    from ai.training.prose.live import engine


class Check:
    """Use training and the ordinary live packet, without any stored requests."""

    def __init__(self, stack: ExitStack, base: Path) -> None:
        """Borrow the lifetime and prepared training directory of a live reader."""
        self.stack = stack
        self.base = base

    @cached_property
    def console(self) -> engine.Console:
        """Build and launch once, when a shorter decision is possible."""
        # The engine itself imports this class. Load its runtime types lazily.
        from ai.training.prose.live import engine  # ruff: ignore[import-outside-top-level]

        binary = compile_program("returns/shorter/live", self.base)
        return engine.Console(self.stack, binary, self.base)

    def offer(self, e: engine.Evidence, *, through: int = 0) -> engine.Decision | None:
        """Return a new answer, or leave the caller's confirmed answer intact."""
        if through not in {0, 3, 12}:
            raise ValueError("Use 0 for six, 3 after X, or 12 from the cut")
        one, three = e.one, e.three
        if not e.witnesses:
            return None
        ballot = e.ballots.get("one")
        if ballot and ballot[11] & 1:
            if ballot[35]:
                return None
            candidate = (*ballot[:3], *ballot[5:8])
        else:
            candidate = (0,) * 6
        revisit = candidate[0] and one.width > 3
        new = 3 <= three.width < one.width and three.sites <= 256
        if not revisit and not new:
            return None
        if len(e.witnesses) != one.sites:
            raise ValueError("Incomplete One placements")
        packet = (
            one.width,
            one.whole,
            one.sites,
            three.width,
            three.sites,
            three.votes,
            *candidate,
            *e.witnesses,
            *e.prompt,
        )
        message = " ".join(map(str, packet))
        if through:
            message = f">{through} {message}"
        result = tuple(map(int, self.console.ask(message).split()))
        return self.decode(result, through=through)

    @staticmethod
    def decode(result: tuple[int, ...], *, through: int = 0) -> engine.Decision | None:
        """Preserve the training origin and both proposed positions in the trace."""
        if result == (0,):
            return None
        if len(result) < 14 or result[0] not in {1, 2}:
            raise ValueError("Malformed shorter proposal")
        from ai.training.prose.live import engine  # ruff: ignore[import-outside-top-level]

        method, origin, x, width, h = result[:5]
        size = max(6, h + width + 3) if through == 3 else through or 6
        if len(result) != size + 8:
            raise ValueError("Incorrect live extension")
        words = engine.short(result[5:11] + result[14:])
        a, b, c = result[11:14]
        lead = f"return [{x},{x + width}) at +{h + 1}, "
        if method == 1:
            note = f"{a} of {b} outside articles return their own phrase, {c} keep the donor phrase"
        else:
            note = f"{a} outside articles agree, strongest literal has {b} of {c} sites"
        via = f"verify_{through}" if through else "shorter"
        return engine.Decision(words, via, origin, lead + note)
