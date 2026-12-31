"""Challenge the pilot writer by replacing every available word beyond each cut."""

from __future__ import annotations

import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.literal.write import compile_writer, generate
from ai.training.prose.prepare import encoded, letters, vocabulary
from ai.training.prose.returns.checks.direct import RULES
from ai.training.prose.returns.checks.grouping import DEST
from ai.training.prose.returns.checks.preflight import BASES, mapped
from ai.training.prose.returns.checks.replay import PW, RW, Tables
from ai.training.prose.run import compile_program

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.returns.checks.direct import Words

PILOT = BASES["pilot"]
KINDS = ("one", "three")


class Question(NamedTuple):
    """Map the same opening to its physical request ID in three different inputs."""

    original: int
    standalone: int
    altered: int


def openings() -> Iterator[tuple[int, str]]:
    """Retain all opportunities with alternatives, plus middle and final cuts."""
    found: set[int] = set()
    for k in KINDS:
        data = mapped(PILOT / "prose" / "returns" / f"dev.{k}.pairs")
        found.update(data[::PW])
    count = 0
    with (PILOT / "links" / "dev.txt").open(encoding="utf-8") as f:
        for line in f:
            row = line.split()
            for q in range(1, len(row) + 1):
                if count in found or q in {(len(row) + 1) // 2, len(row)}:
                    yield count, " ".join(row[:q])
                count += 1


def inputs(base: Path) -> tuple[list[Question], list[int]]:
    """Repeat each selected prefix both alone and with seven unrelated positions."""
    (base / "links").symlink_to((PILOT / "links").resolve())
    dest = base / "prose" / "dev"
    dest.mkdir(parents=True)
    (dest.parent / "train").symlink_to((PILOT / "prose" / "train").resolve())
    path = dest.parent / "returns"
    path.mkdir()
    for name in ("bits", "offset", "earlier"):
        (path / name).symlink_to((PILOT / "prose" / "returns" / name).resolve())
    ids = vocabulary(PILOT / "links" / "index")
    original = ids.copy()
    for s in (PILOT / "prose" / "dev" / "new").read_text(encoding="utf-8").splitlines():
        original[s] = len(original)
    records = []
    lines = []
    at = 0
    for i, prefix in openings():
        w = len(prefix.split())
        lines.extend((prefix, f"{prefix} is zzzprobe{i} . sentence {i} began anew"))
        records.append(Question(i, at + w - 1, at + 2 * w - 1))
        at += 2 * w + 7
    if encoded(lines, ids, dest) != at:
        raise ValueError("Length of changed input")
    letters(ids, dest / "letters")
    return records, [original.get(s, -1) for s in ids]


class Rows:
    """Normalize only word IDs and request addresses after re-encoding the corpus."""

    def __init__(self, base: Path, kind: str) -> None:
        """Record the offsets of each comparison stream by opening."""
        self.data = Tables(base, "dev", kind)
        self.keys = {a.number: a for a in self.data.requests(1) if a.low != a.high}

    def view(self, i: int, translation: list[int] | None) -> tuple[Words, ...]:
        """Recover each matched pair, tie, donor, support count and six-position reply."""
        r = self.data
        parts = [tuple(r.choice[i * 8 : i * 8 + 8])]
        if i in self.keys:
            key = self.keys[i]
            parts.append(key.origins)
            parts.extend(
                tuple(r.pairs[a + 1 : a + PW]) for a in range(key.low, key.high, PW)
            )
            for rule in RULES:
                a = key.output * RW
                out = r.votes[rule][a : a + RW]
                # The pair occupies seven four-byte slots, followed by n, votes and flags.
                words = tuple(translation[w] if translation else w for w in out[10:])
                parts.append((*out[1:10], *words))
        return tuple(parts)


def run() -> None:
    """Reorder and re-encode the openings, then require identical decisions."""
    DEST.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=DEST) as t:
        base = Path(t)
        records, ids = inputs(base)
        generate(compile_writer(base), base, "dev", 1)
        pairs = compile_program("returns/pairs", base)
        votes = compile_program("returns/vote", base)
        folder = base / "prose" / "returns"
        for kind in KINDS:
            subprocess.run(
                [pairs, base, "dev", kind, folder, "1"], check=True, capture_output=True
            )
            (folder / "0").replace(folder / f"dev.{kind}.pairs")
            subprocess.run(
                [votes, base, "dev", kind, folder], check=True, capture_output=True
            )
            for name in RULES:
                (folder / name).replace(folder / f"dev.{kind}.{name}")
            prior = Rows(PILOT, kind)
            altered = Rows(base, kind)
            for q in records:
                expected = prior.view(q.original, None)
                if expected != altered.view(
                    q.standalone, ids
                ) or expected != altered.view(q.altered, ids):
                    raise ValueError(
                        ("Different proposal after changing hidden positions", q)
                    )
            print(
                kind,
                len(records),
                "openings,",
                len(prior.keys),
                "with pairs, two changed inputs agree",
            )


if __name__ == "__main__":
    run()
