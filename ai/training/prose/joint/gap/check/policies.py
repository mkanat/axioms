"""Check the fifteen rules from the study plan under both voting conventions."""

from __future__ import annotations

import subprocess
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from .bounds import PACKED, literal
from .replay import (
    EMPTY,
    GAP,
    HERE,
    PILOT,
    SCRATCH,
    Training,
    ballots,
    compile_cpp,
    read,
)

if TYPE_CHECKING:
    from .replay import Decision, Words


def rules(
    ballot: tuple[Decision, ...], one: Decision, *, whole: bool
) -> dict[str, int]:
    """Translate the study plan into decisions with zero for no assignment."""
    outer, inner, last, main, longest = ballot

    def origin(result: Decision) -> int:
        return result.whole if whole else result.column

    def votes(result: Decision) -> int:
        return result.votes if whole else result.first_votes

    def tie(result: Decision) -> bool:
        return bool(result.flags & (1 if whole else 4))

    extra = main.length - 1 - one.length
    fragile = votes(one) <= 1 or tie(one)
    repeated = votes(main) > 1
    firm = repeated or extra >= 2
    majority = repeated and votes(main) > main.n // 2
    confirmed = majority or (extra >= 2 and fragile)
    strict = not tie(main) and (extra >= 3 or confirmed)
    unknown = origin(last) if not one.n else 0
    carry = last.length > main.length and last.length - 1 >= one.length + 2
    selected = origin(main)
    return {
        "main": selected,
        "outside": origin(outer),
        "inside": origin(inner),
        "last_free": origin(last),
        "longest_first": origin(longest),
        "deep": selected if extra >= 2 else 0,
        "repeated": selected if repeated else 0,
        "firm": selected if firm else 0,
        "wide": selected if extra >= 3 else 0,
        "fragile": selected if fragile else 0,
        "confirmed": selected if confirmed else 0,
        "strict": selected if strict else 0,
        "repair": selected if firm else unknown,
        "carry": selected if firm else origin(last) if carry else 0,
        "selective": selected if strict else unknown,
    }


@dataclass
class Outputs:
    """All offered replies and the subset different from the literal control."""

    full: bytearray = field(default_factory=bytearray)
    changed: bytearray = field(default_factory=bytearray)

    def add(self, i: int, reply: Words, old: Words | None) -> None:
        """Treat immediate End as a reply distinct from abstention."""
        row = PACKED.pack(i, *reply)
        self.full.extend(row)
        if reply != old:
            self.changed.extend(row)


def expected() -> dict[tuple[bool, str], Outputs]:
    """Recompute all retained elections on the verified pilot lower lengths."""
    source = PILOT / "links"
    train = Training(read(source / "train.txt"))
    widths = (GAP / "pilot" / "widths").read_bytes()
    one: dict[Words, Decision] = {(): EMPTY}
    output: dict[tuple[bool, str], Outputs] = defaultdict(Outputs)
    offset = 0
    for row in read(source / "dev.txt"):
        words = train.encode(row)
        for cut in range(1, len(row) + 1):
            i = offset + cut - 1
            q = words[:cut]
            if not (sites := train.sites(q, widths[i])):
                continue
            width = train.width(q)
            key = q[-width:] if width else ()
            if key not in one:
                one[key] = literal(train, key)
            control = one[key]
            votes = tuple(ballots(train, sites, width))
            for whole in (False, True):
                p = control.whole if whole else control.column
                old = train.reply(p) if p else None
                for label, chosen in rules(votes, control, whole=whole).items():
                    if chosen:
                        output[(whole, label)].add(i, train.reply(chosen), old)
        offset += len(row)
    if offset != len(widths) or len(output) != 30:
        raise ValueError("Incomplete coverage")
    return output


def audit() -> None:
    """Compile a fresh copy of the actual emitter and compare every byte."""
    ledgers = expected()
    SCRATCH.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=SCRATCH) as temp:
        exe = Path(temp) / "emit"
        compile_cpp(HERE.parent / "emit.cpp", exe)
        proposals = GAP / "pilot" / "forecasts"
        full, diff = Path(temp) / "full", Path(temp) / "changed"
        for (whole, label), expected_output in sorted(ledgers.items()):
            subprocess.run(
                [exe, PILOT, "dev", proposals, label, str(int(whole)), full, diff],
                stdout=subprocess.DEVNULL,
                check=True,
            )
            if (
                expected_output.full != full.read_bytes()
                or expected_output.changed != diff.read_bytes()
            ):
                raise ValueError(f"Inconsistent {label} {whole=}")
            print(
                "whole" if whole else "column",
                label,
                len(expected_output.full) // PACKED.size,
                len(expected_output.changed) // PACKED.size,
            )


if __name__ == "__main__":
    audit()
