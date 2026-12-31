"""Collect independent placement evidence from other training articles and issue replies."""

from __future__ import annotations

import argparse
import struct
import subprocess
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.returns.fixed.live import Check, Counts, table
from ai.training.prose.run import compile_program, home

if TYPE_CHECKING:
    from collections.abc import Iterator


RESULT = struct.Struct("<6I4B21I")
INFO = struct.Struct("<19I")
LEDGER = struct.Struct("<7I")
MODE = {"whole": "all", "column": "all_columns"}


@dataclass(frozen=True, slots=True)
class Ballot:
    """Record the chosen transfer, original six and independent position evidence."""

    number: int
    fields: tuple[int, ...]
    counts: Counts
    extra: tuple[int, ...]

    @property
    def chosen(self) -> tuple[int, ...]:
        """The result of spelling X out on the winning ballot."""
        return self.fields[13:19]

    @property
    def literal(self) -> tuple[int, ...]:
        """The previous literal winner, which can come from another site."""
        return self.fields[19:25]

    def donor(self, text: memoryview[int]) -> tuple[int, ...]:
        """Recover the whole original reply from the selected donor."""
        out = [0] * 6
        start = self.fields[1] + 1
        for i in range(6):
            out[i] = text[start + i]
            if not out[i]:
                break
        return tuple(out)


def ballots(base: Path, split: str, method: str) -> Iterator[Ballot]:
    """Verify identity and read only the answers, with no evaluation data."""
    folder = base / "prose" / "returns"
    source = folder / f"{split}.one.{MODE[method]}"
    data = folder / "fixed" / f"{split}.{method}.facts"
    with data.open("rb") as f, source.open("rb") as positions:
        while record := positions.read(RESULT.size):
            fields = RESULT.unpack(record)
            if fields[12] & 1:
                facts = INFO.unpack(f.read(INFO.size))
                if facts[0] != fields[0]:
                    raise ValueError("Evidence out of order")
                yield Ballot(fields[0], fields, Counts(*facts[1:6]), facts[6:])
        if f.read(1):
            raise ValueError("Excess records")


def emit(base: Path, split: str, method: str, dest: Path) -> None:
    """Every non-intervention must keep the existing answer, even at a tie."""
    text = table(base / "links" / "index" / "text")
    n = changed = retained = 0
    with dest.open("wb") as f:
        for a in ballots(base, split, method):
            keep = a.counts.retain()
            retained += keep
            result = a.donor(text) if keep else a.chosen
            changed += result != a.chosen
            f.write(LEDGER.pack(a.number, *result))
            n += 1
    print(
        n,
        "issuances,",
        retained,
        "retentions,",
        changed,
        "different outcomes",
        flush=True,
    )


def run(base: Path, split: str, methods: list[str]) -> None:
    """Build each file in a temporary directory before publication."""
    writer = compile_program("returns/fixed/observe", base)
    with TemporaryDirectory(dir=writer.parent) as tmp:
        proposal = Path(tmp) / "proposal"
        for method in methods:
            subprocess.run(
                [writer, base, split, "one", MODE[method], proposal], check=True
            )
            proposal.replace(writer.parent / f"{split}.{method}.facts")
            emit(base, split, method, proposal)
            proposal.replace(writer.parent / f"{split}.{method}.replies")


def replay(base: Path, split: str, method: str, rate: int) -> None:
    """Compare the C++ linked search with an independent direct scan of paragraphs."""
    check = Check(base)
    target = base / "prose" / split
    starts = table(target / "starts")
    text = table(target / "text")
    row = n = 0
    for i, a in enumerate(ballots(base, split, method)):
        if i % rate:
            continue
        while starts[row + 1] - row - 3 <= a.number:
            row += 1
        cut = a.number + row + 3
        reference = check.count(tuple(text[starts[row] : cut]), list(a.fields[1:]))
        if reference != a.counts:
            raise ValueError((row, cut, a, reference))
        n += 1
    print(method, n, "checked by direct search")


def main() -> None:
    """Optionally verify a systematic sample after writing."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--method", choices=tuple(MODE))
    parser.add_argument(
        "--verify", type=int, help="only replay one in every N issued answers"
    )
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("No pilot test")
    base = home(pilot=args.pilot)
    methods = [args.method] if args.method else list(MODE)
    if args.verify is None:
        run(base, args.split, methods)
    elif args.verify > 0:
        for method in methods:
            replay(base, args.split, method, args.verify)
    else:
        parser.error("Check every N, where N is positive")


if __name__ == "__main__":
    main()
