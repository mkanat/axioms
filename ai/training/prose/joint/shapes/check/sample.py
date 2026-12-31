"""Check every saved ranking and independently recount the evidence on three panels."""

from __future__ import annotations

import argparse
import hashlib
import heapq
import io
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.joint.shapes.check.cells import (
    JOINT,
    METHODS,
    Counts,
    choose,
    prepare,
    project,
)
from ai.training.prose.joint.shapes.check.origins import Positions, read_ballots
from ai.training.prose.joint.shapes.check.replay import (
    BASE,
    CHOICES,
    EVIDENCE,
    FRAME,
    OPTION,
    check,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.joint.shapes.check.cells import Matrix
    from ai.training.prose.joint.shapes.check.openings import Words

WORK = BASE / "joint" / "shapes"
SOURCE = Path(__file__).with_name("recount.cpp")
SIZE = 64
RARE = 8192


class Tie(NamedTuple):
    """One stored set of alternatives, in its original tie order."""

    request: int
    visible: Words
    masses: Words
    witnesses: Words
    frequencies: Words
    cells: list[Counts]
    decisions: Words


def unpack(entries: Words) -> Counts:
    """Read an evidence row while preserving separate positions and controls."""
    return Counts(
        entries[:5],
        entries[5:15],
        entries[15:20],
        entries[20:30],
        entries[30:35],
        entries[35:],
    )


def recorded(folder: Path, offsets: memoryview[int], ends: int) -> Iterator[Tie]:
    """Stream each tied question once and reject inconsistent record sizes."""
    with (
        (folder / "frames").open("rb") as frames,
        (folder / "options").open("rb") as options,
        (folder / "evidence").open("rb") as evidence,
        (folder / "choices").open("rb") as choices,
    ):
        last = -1
        start = 0
        while data := frames.read(FRAME.size):
            request, begin, n, *visible = FRAME.unpack(data)
            if request <= last or begin != start or not 2 <= n <= 256 or 0 in visible:
                raise ValueError("Invalid tie grouping")
            last = request
            start += n
            entries = list(OPTION.iter_unpack(options.read(OPTION.size * n)))
            masses = tuple(int(y) for y, _ in entries)
            witnesses = tuple(int(p) for _, p in entries)
            frequencies = tuple(
                offsets[y + 1] - offsets[y] if y else ends for y in masses
            )
            cells = [
                unpack(row)
                for row in EVIDENCE.iter_unpack(evidence.read(EVIDENCE.size * n))
            ]
            if len(set(masses)) != n or len(cells) != n:
                raise ValueError("Incomplete tie group")
            selected = CHOICES.unpack(choices.read(CHOICES.size))
            yield Tie(
                request, tuple(visible), masses, witnesses, frequencies, cells, selected
            )
        if options.read(1) or evidence.read(1) or choices.read(1):
            raise ValueError("Unexpected extra records")


def audit(t: Tie) -> None:
    """Confirm every decision and check that joint observations imply both pairs."""
    for row, frequency in zip(t.cells, t.frequencies, strict=True):
        if not row.singles[0]:
            raise ValueError("Missing pair at the final visible position")
        for c, (i, j) in zip(row.joint, JOINT, strict=True):
            if c > row.singles[-i - 1] or c > row.singles[-j - 1]:
                raise ValueError("Triple exceeds a supporting pair")
        if max(row.singles) > frequency or max(row.displaced_pairs) > frequency:
            raise ValueError("Pair exceeds answer frequency")
        for a, b, total in zip(
            row.singles + row.joint,
            row.displaced_pairs + row.displaced,
            row.loose_pairs + row.loose,
            strict=True,
        ):
            if a + b > total:
                raise ValueError("Two different placements exceed the total count")
    check(choose(t.cells, t.frequencies), t.decisions, "rank", t.request)


class Panel:
    """Take the smallest fixed hash values in a declared group."""

    def __init__(self) -> None:
        """Retain bounded state regardless of corpus size."""
        self.seen = 0
        self.selected: list[tuple[int, Tie]] = []

    def add(self, t: Tie) -> None:
        """Treat the request number as the sole sampling key."""
        self.seen += 1
        digest = hashlib.sha256(f"shape-check-v1/{t.request}".encode("ascii")).digest()
        key = -int.from_bytes(digest, "big")
        if len(self.selected) < SIZE:
            heapq.heappush(self.selected, (key, t))
        elif key > self.selected[0][0]:
            heapq.heapreplace(self.selected, (key, t))


def panels(ties: Iterator[Tie], extra: set[int], *, verify: bool) -> list[Tie]:
    """Keep an unrestricted panel plus two explicit stress cases."""
    groups = {name: Panel() for name in ("unrestricted", "End", "rare")}
    options = 0
    selected = {}
    for t in ties:
        options += len(t.cells)
        if verify:
            audit(t)
        if t.request in extra:
            selected[t.request] = t
        groups["unrestricted"].add(t)
        if 0 in t.masses:
            groups["End"].add(t)
        if max(t.frequencies) <= RARE:
            groups["rare"].add(t)
    if verify:
        print(
            options,
            "options",
            groups["unrestricted"].seen * len(METHODS),
            "decisions verified",
        )
    for name, group in groups.items():
        for _, t in group.selected:
            selected[t.request] = t
        print(name, len(group.selected), "of", group.seen)
    return [selected[i] for i in sorted(selected)]


def scan(
    index: Path, words: int, table: Matrix, prompts: dict[int, Words]
) -> tuple[dict[int, int], dict[int, tuple[Words, Words]]]:
    """Recount the selected keys in one forward pass over the training text."""
    (WORK / "check").mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=WORK / "check") as tmp:
        binary = Path(tmp) / "recount"
        keys = Path(tmp) / "keys"
        openings = Path(tmp) / "openings"
        sites = Path(tmp) / "sites"
        with openings.open("w", encoding="ascii") as stream:
            for request, visible in prompts.items():
                if len(visible) == 5:
                    print(request, *visible, file=stream)
        with keys.open("w", encoding="ascii") as stream:
            for key in table:
                print(key[0], key[1] if len(key) == 3 else 0, key[-1], file=stream)
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-Wall",
                "-Wextra",
                "-Werror",
                "-O3",
                SOURCE,
                "-o",
                binary,
            ],
            check=True,
        )
        result = subprocess.check_output(
            [binary, keys, index / "text", str(words), openings, sites], text=True
        )
        ballots = read_ballots(sites)
    frequency: dict[int, int] = {}
    for key, line in zip(table, io.StringIO(result), strict=True):
        n, *values = map(int, line.split())
        if frequency.setdefault(key[-1], n) != n or len(values) != len(table[key]):
            raise ValueError("Malformed recount")
        table[key] = values
    return frequency, ballots


def verify_sample(
    index: Path, size: int, group: list[Tie], prompts: dict[int, Words]
) -> None:
    """Check the evidence and vote results on the union, counting overlaps once."""
    table = prepare((t.visible, y) for t in group for y in t.masses)
    frequency, origins = scan(index, size, table, prompts)
    selected = {t.request: t for t in group}
    for request, visible in prompts.items():
        masses, witnesses = origins.pop(request) if len(visible) == 5 else ((), ())
        if request in selected:
            t = selected[request]
            check(visible, t.visible, "prefix", request)
            check(masses, t.masses, "options", request)
            check(witnesses, t.witnesses, "witnesses", request)
        elif masses:
            raise ValueError(f"Eligible tie missing at {request}")
    if origins or set(selected) - set(prompts):
        raise ValueError("Unmatched prompts")
    print(len(prompts), "openings", len(prompts) - len(group), "ineligible")
    options = 0
    for t in group:
        cells = [project(table, t.visible, y) for y in t.masses]
        for got, saved in zip(cells, t.cells, strict=True):
            check(got.flatten(), saved.flatten(), "sampled counts", t.request)
        counts = tuple(frequency[y] for y in t.masses)
        check(counts, t.frequencies, "frequency", t.request)
        check(choose(cells, counts), t.decisions, "recounted ballot", t.request)
        options += len(t.masses)
    print(
        len(group), "distinct ties", options, "options", 45 * options, "counts verified"
    )


def main() -> None:
    """Use --ranks-only to avoid opening the training text."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", choices=("pilot", "dev", "test"))
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--ranks-only", action="store_true")
    options.add_argument("--sample-only", action="store_true")
    args = parser.parse_args()
    base = BASE / "pilot" if args.data == "pilot" else BASE.parent
    index = base / "links" / "index"
    starts = (index / "starts").stat().st_size // 4 - 1
    offsets = memoryview((index / "counts").read_bytes()).cast("I")
    ties = recorded(WORK / args.data, offsets, starts)
    if args.ranks_only:
        panels(ties, set(), verify=True)
        return
    pilot = args.data == "pilot"
    target = base / "prose" / ("dev" if pilot else args.data)
    positions = Positions(target, pilot=pilot)
    controls = positions.controls(SIZE)
    group = panels(ties, controls, verify=not args.sample_only)
    size = len(offsets) - 1
    offsets.release()
    prompts = positions.visible(controls | {t.request for t in group})
    verify_sample(index, size, group, prompts)


if __name__ == "__main__":
    main()
