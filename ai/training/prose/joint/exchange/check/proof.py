"""Verify proposed sixes and every required self-displacement on actual rows."""

from __future__ import annotations

from dataclasses import dataclass, field
from struct import Struct
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections import Counter

    from ai.training.prose.joint.gap.check.replay import Words

    from .votes import Archive, Record

PROOF = Struct("<8I")
MISSING = 2**32 - 1


@dataclass
class Survey:
    """Directly test existence, allowing different valid witness addresses."""

    source: Archive
    repeats: dict[tuple[int, int], bool] = field(default_factory=dict)

    def present(self, words: Words) -> bool:
        """Look up the rarest adjacent pair and require a complete six."""
        ends = [self.source.hits(words[j - 1 : j + 1]) for j in range(1, 6)]
        j = min(range(5), key=lambda j: len(ends[j]))
        for address in ends[j]:
            start = address - j - 1
            if start >= 2 and tuple(self.source.text[start : start + 6]) == words:
                return True
        return False

    def at(self, p: int, x: int, d: int) -> bool:
        """Require exactly d positions between equal Mass addresses in one row."""
        text = self.source.text
        return (
            2 <= p < len(text) - d
            and text[p] == text[p + d] == x
            and 0 not in text[p : p + d + 1]
        )

    def seen(self, x: int, d: int) -> bool:
        """Exhaust training uses until the required displacement is witnessed."""
        key = (x, d)
        if key not in self.repeats:
            self.repeats[key] = any(self.at(p, x, d) for p in self.source.hits((x,)))
        return self.repeats[key]

    def check(self, a: Record, proof: bytes, tally: Counter[str]) -> None:
        """Check all absence claims as well as every offered address."""
        i, six, *pairs = PROOF.unpack(proof)
        if i != a.request:
            raise ValueError(f"Disordered proof at {a.request}")
        words = a.response(self.source)
        if 0 in words:
            if six != MISSING:
                raise ValueError(f"End counted as six at {i}")
            tally["short"] += 1
        else:
            certain = self.present(words)
            if bool(six) != certain or (
                six and tuple(self.source.text[six : six + 6]) != words
            ):
                raise ValueError(f"Wrong six at {i}")
            tally["known_six" if certain else "new_six"] += 1
        needs_new = False
        for j, p in enumerate(pairs):
            if not (a.mask & (1 << j)):
                if p:
                    raise ValueError(f"Extraneous displacement at {i}")
                continue
            d = a.d + j
            if bool(p) != self.seen(a.x, d) or (p and not self.at(p, a.x, d)):
                raise ValueError(f"Wrong self-displacement at {i} column {j}")
            tally["known_distance" if p else "new_distance"] += 1
            needs_new |= p == 0
        tally["needs_new_distance"] += needs_new
        tally["unknown_recipient"] += not a.frequency
        tally["familiar_needs_new"] += needs_new and a.frequency > 0
