"""Read the two-source experiment without opening any reference descriptions."""

from __future__ import annotations

from contextlib import ExitStack
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.write.run import CHECKS, digest
from ai.training.descriptions.write.score import trial, verify

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path
    from typing import TextIO

    from ai.training.descriptions.write.score import Answer, Words

WRITERS = ("repair", "joined", "formed", "exclusive")
CONTROLS = ("left", "right", "first", "last", "neither", "swapped")


class Counts(NamedTuple):
    """Set sizes before and after each restriction."""

    retained: int
    changed: int
    pairs: int
    distinct: int
    formed: int
    checked: int
    repairs: int
    elected: int


class Repair(NamedTuple):
    """One proposed correction to the initial whole answer."""

    donor: int
    x: int
    w: int
    d: int
    v: int
    agreement: int
    supporters: int
    familiar: int


class Pair(NamedTuple):
    """Identify both incoming intervals and the unchanged joining Collection."""

    left: int
    right: int
    x: int
    w: int
    d: int
    v: int
    z: int
    u: int
    h: int
    k: int
    old_a: int
    old_b: int
    a: int
    b: int
    width: int
    gap: int
    edges: int
    broken: int
    agreement: int
    supporters: int
    familiar: int


class TrialRow(NamedTuple):
    """One visible paragraph and the results of every proposed combination."""

    page: int
    prompt: Words
    replies: dict[str, Answer]
    counts: Counts
    repair: Repair
    pairs: dict[str, Pair]

    def active(self, name: str) -> bool:
        """Require agreement between the traces and the decision to answer."""
        result = self.replies[name]
        n = self.repair.supporters if name == "repair" else self.pairs[name].supporters
        if (result.state == "end") != bool(n) or bool(result.words) != bool(n):
            raise ValueError(("Offer mismatch", self.page, name))
        return bool(n)

    def validate(self) -> None:
        """Verify nesting of opportunities and distinction from every single control."""
        offered = {name: self.active(name) for name in WRITERS}
        n = self.counts
        if (
            self.replies["selected"].state != "end"
            or offered["joined"] != bool(n.pairs)
            or offered["formed"] != bool(n.formed)
            or offered["repair"] != bool(n.repairs)
        ):
            raise ValueError(("Incorrect admission", self.page))
        if (
            n.checked > min(8, n.formed)
            or not n.formed <= n.distinct <= n.pairs
            or (offered["exclusive"] and not offered["formed"])
        ):
            raise ValueError(("Invalid scale", self.page))
        for name in ("formed", "exclusive"):
            for suffix in CONTROLS:
                comparison = self.replies[name + "_" + suffix]
                if offered[name] and (
                    comparison.state != "end" or comparison == self.replies[name]
                ):
                    raise ValueError(("Confounded comparison", self.page, name, suffix))
                if not offered[name] and comparison.state != "pass":
                    raise ValueError("Missing abstention")
            if self.pairs[name].familiar:
                raise ValueError("Reused a complete conventional proposal")


def open_votes(stack: ExitStack, base: Path, split: str) -> dict[str, TextIO]:
    """Verify file identities and compare the elected control with its first run."""
    folder = base / "combine"
    seal = folder / f"{split}.blank.sha256"
    verify(seal)
    initial = folder / f"{split}.selected.blank.tsv"
    if digest(initial) != digest(
        base / "breadth" / f"{split}.linked_positions.blank.tsv"
    ):
        raise ValueError("Earlier choice differs")
    files: dict[str, TextIO] = {}
    for row in seal.read_text(encoding="utf-8").splitlines():
        path = folder / row.split("/")[-1]
        if path.name.endswith(".blank.tsv"):
            files[path.name.split(".")[1]] = stack.enter_context(
                path.open(encoding="utf-8")
            )
    return files


def decode(
    i: int, prompt: str, replies: dict[str, Answer], fields: tuple[int, ...]
) -> TrialRow:
    """Cross-check the row of positions with all issued replies."""
    if len(fields) != 79:
        raise ValueError("Unexpected field count")
    pairs = {
        name: Pair(*fields[j : j + 21])
        for name, j in zip(WRITERS[1:], (16, 37, 58), strict=True)
    }
    row = TrialRow(
        i,
        tuple(prompt.casefold().split()),
        replies,
        Counts(*fields[:8]),
        Repair(*fields[8:16]),
        pairs,
    )
    row.validate()
    return row


def cases(base: Path, split: str, *, pilot: bool = False) -> Iterator[TrialRow]:
    """Read each supplied paragraph with its current decisions and their locations."""
    folder = base / "combine"
    source = CHECKS / "pilot" if pilot else CHECKS
    with ExitStack() as stack:
        files = open_votes(stack, base, split)
        rows = stack.enter_context(
            (source / f"{split}.blank.tsv").open(encoding="utf-8")
        )
        evidence = stack.enter_context(
            (folder / f"{split}.blank.events.tsv").open(encoding="utf-8")
        )
        for i, (line, trace) in enumerate(zip(rows, evidence, strict=True)):
            r, k, p, opening = line.rstrip("\n").split("\t")
            page, cut, *fields = map(int, trace.split())
            if (int(r), int(k), opening, page, cut) != (i, 0, "", i, 0):
                raise ValueError("Different input or order")
            yield decode(i, p, trial(files, i, 0), tuple(fields))
        if any(f.readline() for f in files.values()):
            raise ValueError("Extra replies")
