"""Audit every proposed exchange against both complete training snapshots."""

from __future__ import annotations

import argparse
import subprocess
from collections import defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.index import shards
from ai.training.revisions.movement.data import COHORTS, build
from ai.training.revisions.movement.frames import END, START
from ai.training.revisions.movement.run import Experiment
from ai.training.revisions.movement.score import Summary, read_choices, results, table
from ai.training.revisions.movement.write import Writer, bounded

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.revisions.movement.data import Pieces, Words
    from ai.training.revisions.movement.score import Result

WIDTH = 32


class Contents(NamedTuple):
    """Presence of six complete sequences in a set of earlier paragraphs."""

    old: bool
    new: bool
    old_local: bool
    new_local: bool
    old_long: bool
    new_long: bool


def folded(sequence: Words) -> str:
    """Make an intentionally forgiving case-insensitive copy check."""
    return " ".join(w if w in {START, END} else w.casefold() for w in sequence)


def phrases(source: Words, at: int, p: Pieces) -> Iterator[str]:
    """Expand equally around a source span, then reuse both flanks at their new offsets."""
    if len(p.old) > WIDTH or source[at : at + len(p.old)] != p.old:
        raise ValueError("Cannot place original span")
    begin = max(0, min(len(source) - WIDTH, at - (WIDTH - len(p.old)) // 2))
    stop = min(begin + WIDTH, len(source))
    for occupancy in (p.old, p.new):
        yield folded(occupancy)
    for occupancy in (p.old, p.new):
        yield folded(bounded(source, at, p, occupancy))
    for occupancy in (p.old, p.new):
        left = source[begin:at]
        right = source[at + len(p.old) : stop]
        if len(source) <= WIDTH:
            left, right = (START, *left), (*right, END)
        yield folded(left + occupancy + right)


def expose(trial: Experiment, ids: dict[str, int]) -> None:
    """Give the training scanner only proposed positions and visible old text."""
    writer = Writer(trial.movements)
    dest = trial.directory / f"{trial.split}.requests"
    with (
        trial.input.open(encoding="utf-8") as source,
        trial.ledger.open(encoding="ascii") as ledger,
        dest.open("w", encoding="ascii") as output,
    ):
        for i, (text, line) in enumerate(zip(source, ledger, strict=True)):
            c = read_choices(line, i)["all"]
            if not c:
                continue
            old = tuple(text.split())
            p = writer.prior.rules[c.rule].frame.placement(old, c.at)
            refs = [ids.setdefault(key, len(ids)) for key in phrases(old, c.at, p)]
            print(i, *refs, file=output)


def find(exe: Path, source: Path, requests: Path, output: Path) -> None:
    """Scan one ordinary positional text index in order."""
    print(source, flush=True)
    with output.open("wb") as out:
        subprocess.run([exe, source, requests], stdout=out, check=True)


def scan(root: Path, edition: str, indices: list[Path]) -> None:
    """Pool hits over every part of the same training edition."""
    exe = build(root.parent, "attested")
    requests = root.with_suffix(".phrases")
    with requests.open("rb") as f:
        matches = bytearray(sum(1 for _ in f))
    for i, index in enumerate(indices):
        path = root.with_suffix(f".{edition}.{i}")
        find(exe, index, requests, path)
        with path.open(encoding="ascii") as offsets:
            for j, line in zip(range(len(matches)), offsets, strict=True):
                matches[j] |= int(line) > 0
    root.with_suffix(f".{edition}").write_bytes(matches)
    print(edition, sum(matches), "of", len(matches), flush=True)


def labels(earlier: Contents, later: Contents, claim: Result) -> Iterator[str]:
    """Novel here always means absent from every training paragraph after folding."""
    yield "all"
    before, after = earlier.old or later.old, earlier.new or later.new
    if not before:
        yield "old_absent"
    if not after:
        yield "new_absent"
        if not before:
            yield "both_absent"
        if not any(w.isdecimal() for w in claim.p.old):
            yield "new_absent_no_decimal"
        if max(len(claim.p.x), len(claim.p.y)) > 1:
            yield "new_absent_multiple"
    yield from nearby(earlier, later, claim)


def nearby(earlier: Contents, later: Contents, claim: Result) -> Iterator[str]:
    """Check fixed distance neighborhoods and longer views separately."""
    if not (earlier.new_local or later.new_local):
        yield "new_local_absent"
    if not (earlier.old_local or later.old_local):
        yield "old_local_absent"
    if not (earlier.old_long or later.old_long):
        yield "old_window_absent"
    if not (earlier.new_long or later.new_long):
        yield "new_window_absent"
    if not any((earlier.old_long, earlier.new_long, later.old_long, later.new_long)):
        yield "both_windows_absent"
        if not (earlier.new_local or later.new_local):
            yield "also_new_local_absent"
        if claim.role != "seen":
            yield "also_fresh_exchange"
    if earlier.new:
        yield "new_seen_2023"
    if later.new:
        yield "new_seen_2026"


def presence(trial: Experiment, root: Path) -> Iterator[tuple[int, Contents, Contents]]:
    """Recover training memberships for every issued proposal in ledger order."""
    earlier = root.with_suffix(".first").read_bytes()
    later = root.with_suffix(".second").read_bytes()
    with (trial.directory / f"{trial.split}.requests").open(encoding="ascii") as f:
        for line in f:
            i, *refs = map(int, line.split())
            a = Contents(*(bool(earlier[key]) for key in refs))
            b = Contents(*(bool(later[key]) for key in refs))
            yield i, a, b


def summarize(trial: Experiment, root: Path) -> None:
    """Check copy exposure against both complete editions before opening answers."""
    grouped: defaultdict[tuple[str, ...], Summary] = defaultdict(Summary)
    for label in ("any", "majority"):
        grouped[(label, "all")] = Summary()
    writer = Writer(trial.movements)
    positions = presence(trial, root)
    for row in results(trial, writer):
        r = row.replies["all"]
        if not r:
            continue
        i, a, b = next(positions)
        if row.index != i:
            raise ValueError("Stale request sequence")
        for group in labels(a, b, r):
            grouped[("any", group)].add(row, r)
            if r.majority:
                grouped[("majority", group)].add(row, r)
    if next(positions, None):
        raise ValueError("Extra requests")
    for item in grouped.values():
        item.page(-1)
    path = trial.directory / f"{trial.split}.novel.tsv"
    table(path, grouped, "threshold\tgroup")


def main() -> None:
    """Use one request file for both cohorts, but never pool their scores."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("request", "scan", "measure"))
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    parser.add_argument("--pilot", action="store_true")
    a = parser.parse_args()
    if a.pilot and a.split != "dev":
        parser.error("Only the development split has a rehearsal")
    trials = [Experiment(cohort, a.split, a.pilot) for cohort in COHORTS]
    root = trials[0].directory.parent / a.split
    if a.step == "request":
        ids: dict[str, int] = {}
        for trial in trials:
            expose(trial, ids)
        with root.with_suffix(".phrases").open("w", encoding="utf-8") as f:
            for key in ids:
                print(key, file=f)
    elif a.step == "scan":
        if a.pilot:
            # Test the scanner only. This deliberately tiny index serves both sides.
            pilot = Path("tmp/symbols/prose/pilot/links/index")
            scan(root, "first", [pilot])
            scan(root, "second", [pilot])
        else:
            scan(root, "first", [part.directory for part in shards()])
            scan(root, "second", [Path("tmp/symbols/links/index")])
    else:
        for trial in trials:
            summarize(trial, root)


if __name__ == "__main__":
    main()
