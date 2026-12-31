"""Replay each distinct suffix from a literal sub-Collection in the shared index."""

from __future__ import annotations

import argparse
import csv
from array import array
from collections import Counter
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT, Index
from ai.training.recurrence.survey import DIRECTORY

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

HORIZON = 6
type Words = tuple[int, ...]


class Evidence(NamedTuple):
    """A candidate Mass or Collection and all its winning statistics."""

    value: Words
    votes: int
    ties: int
    first: int


class Fixed(NamedTuple):
    """The two predictions with no new suffix search."""

    pages: int
    whole: Evidence
    column: tuple[Evidence, ...]


@dataclass(slots=True)
class Check:
    """What must be true every time this exact suffix is chosen."""

    sites: int
    first: Evidence
    fixed: Fixed | None = None
    failed: set[int] = field(default_factory=set)


def split(text: str) -> Words:
    """Parse space-separated numbers."""
    return tuple(map(int, text.split()))


type Fields = dict[str, str]


def output_path(arm: str, row: Fields, trace: Fields) -> tuple[Evidence, ...]:
    """Zip the token, vote and witness sequences, checking lengths."""
    return tuple(
        Evidence((x,), count, tied, first)
        for x, count, tied, first in zip(
            split(row[arm]),
            split(trace[arm + "_votes"]),
            split(trace[arm + "_ties"]),
            split(trace[arm + "_origins"]),
            strict=True,
        )
    )


def verify_claims(
    request: Words,
    row: Fields,
    trace: Fields,
    checks: dict[Words, Check],
    abstain: set[int],
) -> None:
    """Register each search and its one-column extension to the left."""
    if any(request[:2] != (int(a["row"]), int(a["cut"])) for a in (row, trace)):
        raise ValueError("Different requests")
    prefix = list(request[2 : 2 + request[1]])
    path = output_path("refresh", row, trace)
    if not 1 <= len(path) <= HORIZON or any(e.value == (0,) for e in path[:-1]):
        raise ValueError("Invalid continuation")
    for j, (w, n, e) in enumerate(
        zip(
            split(trace["refresh_widths"]),
            split(trace["refresh_sites"]),
            path,
            strict=True,
        )
    ):
        if not 0 < w <= len(prefix):
            raise ValueError("Invalid width")
        k = tuple(prefix[-w:])
        check = checks.setdefault(k, Check(n, e))
        if n != check.sites or e != check.first:
            raise ValueError("Different answers to the same query")
        if j == 0:
            if int(row["width"]) != w or int(row["sites"]) != n or w < 3:
                raise ValueError("Wrong initial suffix")
            whole = Evidence(
                split(row["whole"]),
                int(trace["whole_votes"]),
                int(trace["whole_ties"]),
                int(trace["whole_origin"]),
            )
            fixed = Fixed(int(row["pages"]), whole, output_path("column", row, trace))
            if check.fixed is not None and check.fixed != fixed:
                raise ValueError("Inconsistent proposals")
            check.fixed = fixed
        if len(prefix) > w:
            check.failed.add(prefix[-1 - w])
        prefix.extend(e.value)
    if len(path) < HORIZON and prefix[-1]:
        abstain.add(prefix[-1])


def ledger(requests: Path, output: Path) -> tuple[dict[Words, Check], set[int]]:
    """Ensure all repeated searches agree, then collect the distinct claims."""
    checks: dict[Words, Check] = {}
    abstain: set[int] = set()
    with (
        requests.open(encoding="ascii") as source,
        output.with_suffix(".tsv").open(encoding="ascii") as answers,
        output.with_suffix(".evidence").open(encoding="ascii") as traces,
    ):
        rows = csv.DictReader(answers, delimiter="\t")
        proofs = csv.DictReader(traces, delimiter="\t")
        for req, row, proof in zip(source, rows, proofs, strict=True):
            verify_claims(split(req), row, proof, checks, abstain)
    return checks, abstain


def origins(index: Index, words: Words) -> Sequence[int]:
    """Select a short run, then compare the entire Collection at each occurrence."""
    n = len(words)
    if n <= 3:
        return index.witnesses(words, n)
    location = n - 3
    pool = index.witnesses(words, 3)
    for i in range(n - 4, -1, -1):
        if len(pool) < 20:
            break
        alternative = index.witnesses(words[i : i + 3], 3)
        if len(alternative) < len(pool):
            location = i
            pool = alternative
    text = index.text
    search = array("I", words)
    offset = 2 + location
    return [
        p - offset + n - 1
        for p in pool
        if p >= offset and text[p - offset : p - offset + n] == search
    ]


def winner[T](counts: Counter[T]) -> tuple[int, set[T]]:
    """Keep every leading type before settling ties in corpus order."""
    votes = max(counts.values())
    return votes, {x for x, n in counts.items() if n == votes}


def one(t: Index, matches: Sequence[int], d: int) -> Evidence:
    """Reproduce one column and its earliest supporting occurrence."""
    text = t.text
    votes, tied = winner(Counter(text[p + d] for p in matches))
    first = min(p for p in matches if text[p + d] in tied)
    return Evidence((text[first + d],), votes, len(tied), first)


def fixed_outputs(
    t: Index, matches: Sequence[int], first: Evidence, pages: int
) -> Fixed:
    """Read to the boundary and compare whole continuations as complete tuples."""

    # Keep distinct tails compact even for a single common final word.
    def after(p: int) -> bytes:
        span = t.text[p + 1 : p + 1 + HORIZON]
        for i, w in enumerate(span):
            if not w:
                return span[: i + 1].tobytes()
        return span.tobytes()

    votes, tied = winner(Counter(map(after, matches)))
    p = min(p for p in matches if after(p) in tied)
    whole = Evidence(tuple(memoryview(after(p)).cast("I")), votes, len(tied), p)
    column = [first]
    for j in range(1, HORIZON):
        selected = column[-1].value[0]
        if not selected:
            break
        matches = [z for z in matches if t.text[z + j] == selected]
        column.append(one(t, matches, j + 1))
    return Fixed(pages, whole, tuple(column))


def verify(t: Index, k: Words, check: Check) -> None:
    """Prove the suffix maximal and both forms of voting exact."""
    n = len(k)
    matches = origins(t, k)
    if len(matches) != check.sites or one(t, matches, 1) != check.first:
        raise ValueError(f"Incorrect next column for {k}")
    pages: set[int] = set()
    candidates: dict[int, set[int]] = {w: set() for w in check.failed}
    for p in matches:
        if check.fixed or len(pages) < 3:
            pages.add(t.row(p))
        left = t.text[p - n]
        if left in candidates:
            candidates[left].add(t.row(p))
    if len(pages) < 3 or any(len(ids) >= 3 for ids in candidates.values()):
        raise ValueError(f"Incorrect suffix width for {k}")
    if check.fixed and check.fixed != fixed_outputs(
        t, matches, check.first, len(pages)
    ):
        raise ValueError(f"Incorrect fixed suffix proposals for {k}")


def run(split_name: str) -> None:
    """Audit all suffixes without consulting the hidden targets."""
    root = DIRECTORY / "encyclopedia"
    checks, abstain = ledger(
        root / f"{split_name}.requests", DIRECTORY / "suffix" / split_name
    )
    print(
        "Distinct suffixes",
        len(checks),
        "abstention spellings",
        len(abstain),
        flush=True,
    )
    t = Index(ROOT / "encyclopedia" / "index")
    for x in abstain:
        if len({t.row(p) for p in t.witnesses([x], 1)}) >= 3:
            raise ValueError(f"Incorrect abstention after {x}")
    for j, (k, check) in enumerate(checks.items(), 1):
        verify(t, k, check)
        if j % 50000 == 0:
            print(j, flush=True)
    print("Verified all", sum(x.sites for x in checks.values()), "occurrences")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
