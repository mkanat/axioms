"""Check full-prefix continuations on the preselected subset of issued trials."""

from __future__ import annotations

import csv
from collections import Counter
from struct import Struct
from typing import TYPE_CHECKING

from ai.training.prose.paths.cycles import Matched, Opening, expand, place, survival
from ai.training.prose.paths.sample import MISSING, Step, claims, numbers, visible

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.paths.cycles import Edges
    from ai.training.prose.paths.sample import Words

RECORD = Struct("<465I")
type Trace = tuple[Step, ...]


def fate(state: Words, trace: Trace) -> str:
    """Classify from this path alone, counting the first repeated state."""
    seen = {state: 0}
    for j, step in enumerate(trace, 1):
        if step.mass in {0, MISSING}:
            return "end" if not step.mass else "silent"
        state = (*state, step.mass)[-step.w3 :] if step.w3 else ()
        if state in seen:
            return f"cycle_{j - seen[state]}"
        seen[state] = j
    return "unresolved"


def match(position: int, trace: Trace, text: memoryview[int]) -> Matched:
    """Determine agreement before an incorrect or unavailable decision."""
    for i, step in enumerate(trace):
        if step.mass != text[position + i + 1]:
            return Matched(i, 0)
        if not step.mass:
            return Matched(i, 1)
    return Matched(len(trace), -1)


def inspect(item: Opening, trace: Trace, h: int, agreement: Matched) -> tuple[int, ...]:
    """Locate the generated path relative to its initial alignment."""
    step = trace[h - 1]
    if step.mass in {0, MISSING}:
        return (0,) * 9
    width = len(item.state) + h
    exact = agreement.real >= h
    return (
        1,
        int(step.w3 >= width),
        int(step.w1 >= width),
        int(h < step.w1 < width),
        int(h == step.w1),
        int(h > step.w1),
        int(exact),
        int(exact and h > step.w1),
        width - step.w3,
    )


def openings(
    source: Path, out: Path, k: int, *, pilot: bool
) -> list[tuple[Opening, Trace]]:
    """Require the new full decisions to agree with all earlier common states."""
    starts, text, pages = (
        numbers(source / name) for name in ("starts", "text", "pages")
    )
    screen = numbers(source.parent / "overlap" / f"{source.name}.rows")
    data = iter(RECORD.iter_unpack((out / "nested").read_bytes()))
    edges: Edges = {}
    samples: list[tuple[Opening, Trace]] = []
    row = 0
    for claim in claims(out / "claims"):
        row, p = visible(starts, claim, row)
        state = tuple(text[p + 1 - claim.w3 : p + 1])
        place(edges, state, claim.trace[k])
        if claim.i * 11400714819323198485 % (1 << 64) >= 1 << (58 if pilot else 50):
            continue
        record = next(data)
        if record[0] != claim.i:
            raise ValueError("Unexpected opening")
        clear = not any(screen[2 * row : 2 * row + 2])
        item = Opening(claim.i, state, pages[row], clear, p, starts[row + 1] - 2 - p)
        start = 1 + k * 232
        extra = tuple(Step(*record[j : j + 4]) for j in range(start, start + 232, 4))
        samples.append((item, claim.trace[k] + extra))
    if next(data, None) is not None:
        raise ValueError("Unprocessed nested trials")
    expand(out / "extra", k, edges)
    for item, path in samples:
        place(edges, item.state, path)
    return samples


def analyze(base: Path, split: str, out: Path, *, pilot: bool) -> None:
    """Publish paired fates, generation counts and agreement by horizon."""
    source = base / "prose" / split
    text = numbers(source / "text")
    trials = [openings(source, out, k, pilot=pilot) for k in (0, 1)]
    starts = [item for item, _ in trials[0]]
    if starts != [item for item, _ in trials[1]]:
        raise ValueError("Different nested openings")
    runs = [[match(item.position, path, text) for item, path in arm] for arm in trials]
    survival(out / "nested-long.tsv", starts, runs)
    with (out / "nested.tsv").open("w", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(
            [
                "method",
                "clear",
                "h",
                "n",
                "real",
                "pages",
                "retained",
                "shorter",
                "alone",
                "new",
                "exact",
                "exact_new",
                "loss",
            ]
        )
        for clear in (0, 1):
            for k, name in enumerate(("three_1", "joint_1")):
                for h in (6, 12, 24, 36, 60, 64):
                    entries = [
                        inspect(item, path, h, result)
                        for (item, path), result in zip(trials[k], runs[k], strict=True)
                        if not clear or item.clear
                    ]
                    values = tuple(map(sum, zip(*entries, strict=True)))
                    writer.writerow((name, clear, h, len(entries), *values))
    with (out / "fates.tsv").open("w", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(["clear", "three", "joint", "n"])
        for clear in (0, 1):
            paired = Counter(
                (fate(item.state, a), fate(item.state, b))
                for (item, a), (_, b) in zip(trials[0], trials[1], strict=True)
                if not clear or item.clear
            )
            for key, n in sorted(paired.items()):
                writer.writerow((clear, *key, n))
