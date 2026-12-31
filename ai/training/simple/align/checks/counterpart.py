"""Recount support for every linked pair after the unpaired search has closed."""

from __future__ import annotations

import argparse
import csv
import math
import struct
from collections import Counter
from dataclasses import astuple, dataclass, field, fields
from typing import TYPE_CHECKING

from ai.training.simple.align.checks.ground import (
    LIMIT,
    NAMES,
    Decision,
    Passage,
    agreements,
)
from ai.training.simple.align.checks.spelling import (
    COHORTS,
    SIDES,
    Source,
    origins,
    strings,
    tokens,
)
from ai.training.simple.align.checks.verify import (
    DATA,
    MASKS,
    RECORD,
    check_seals,
    save,
)

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.simple.align.checks.spelling import Origin

SCORES = struct.Struct("<14I")
REVERSE = struct.Struct("<III")
MAX_ORIGINS = 550_000
EMPTY = 2**32 - 1
type Incidence = dict[Origin, list[int]]
type ReportKey = tuple[str, str, str, str]


def check_pairs(ordinary: Source, simple: Source, folder: Path) -> None:
    """Confirm every answer using independently shuffled row addresses."""
    for edition in (ordinary, simple):
        edition.verify_keys(folder)
    if ordinary.first != simple.first or len(ordinary.lines) != len(simple.lines):
        raise ValueError("Inconsistent source boundaries")
    with (folder / "key" / "answers").open(encoding="ascii") as entries:
        for n, answer in zip(simple.order, entries, strict=True):
            if int(answer) != ordinary.index[n]:
                raise ValueError("Inconsistent correspondence")


def common(ordinary: Source, simple: Source, n: int, *, hidden: bool) -> set[Origin]:
    """Identify spellings whose counts can affect the linked pair's admission."""
    a = strings(tokens(ordinary.lines[n]), hidden=hidden)
    b = strings(tokens(simple.lines[n]), hidden=hidden)
    return origins(a) & origins(b)


def gather(
    ordinary: Source,
    simple: Source,
    start: int,
    *,
    hidden: bool,
    capacity: int,
) -> tuple[range, Incidence]:
    """Bound memory while retaining all shared origins of a block of pairs."""
    table: Incidence = {}
    stop = start
    while stop < len(ordinary.lines) and len(table) < capacity:
        for word in common(ordinary, simple, stop, hidden=hidden):
            table.setdefault(word, [0, 0, 0, 0])
        stop += 1
    if stop == start:
        raise ValueError("No rows gathered")
    return range(start, stop), table


def census(table: Incidence, editions: tuple[Source, Source], *, hidden: bool) -> None:
    """Count in two full pools followed by their two training subsets."""
    for side, source in enumerate(editions):
        for n, text in enumerate(source.lines):
            view = strings(tokens(text), hidden=hidden)
            for key in origins(view):
                if (tally := table.get(key)) is not None:
                    tally[side] += 1
                    if n < source.train:
                        tally[side + 2] += 1


@dataclass(slots=True)
class Admission:
    """How many source pairs retain a proposal route under each reference count."""

    pairs: int = 0
    sharing: int = 0
    training_count: int = 0
    training_plus_pair: int = 0
    full_except_pair: int = 0
    full: int = 0
    closed_by_others: int = 0
    closed_by_self: int = 0
    lost_any_origin: int = 0

    def scores(
        self, a: Passage, b: Passage, table: Incidence, *, incoming: bool
    ) -> tuple[int, ...]:
        """Independently compute each score of the corresponding pair."""
        shared = origins(a.view) & origins(b.view)
        active = {}
        training = 0
        alone = omitted = False
        for key in shared:
            left, right, first, second = table[key]
            if not (
                left >= first + incoming
                and right >= second + incoming
                and left
                and right
            ):
                raise ValueError("Missing paired witnesses")
            base = max(first, second)
            total = max(left, right)
            training += base <= LIMIT
            alone |= base + incoming <= LIMIT
            omitted |= total - 1 <= LIMIT
            if total <= LIMIT:
                active[key] = 129 - left - right
        self.pairs += 1
        self.sharing += bool(shared)
        self.training_count += bool(training)
        self.training_plus_pair += alone
        self.full_except_pair += omitted
        self.full += bool(active)
        self.closed_by_others += alone and not active
        self.closed_by_self += omitted and not active
        self.lost_any_origin += training > len(active)
        if not active:
            return (0,) * len(NAMES)
        return tuple(
            Decision(rank).fields()[0] if rank[0] else 0
            for rank in agreements(a, b, active)
        )


@dataclass(slots=True)
class Totals:
    """Partition the cases by the winning set, then reconstruct report fields."""

    n: int = 0
    links: int = 0
    admitted: int = 0
    abstain: int = 0
    unique_miss: int = 0
    chosen_with_tie: int = 0
    tied_miss: int = 0
    winning_sizes: Counter[int] = field(default_factory=Counter)
    mutual_hits: int = 0
    mutual_misses: int = 0
    strict_hits: int = 0
    strict_misses: int = 0
    same_choice: int = 0
    lost: int = 0
    gained: int = 0

    def inspect(
        self,
        indices: tuple[int, int],
        ballot: tuple[int, ...],
        reverse: bytes,
        k: int,
        true_score: int,
    ) -> None:
        """Classify the choice, counting tie credit by the size of each winning set."""
        q, correct = indices
        top, selected, size = ballot[3 * k : 3 * k + 3]
        if (
            (not size) != (selected == EMPTY)
            or bool(size) != bool(top)
            or size > ballot[-1]
        ):
            raise ValueError("Malformed ballot")
        winner = bool(top) and true_score == top
        chosen = selected == correct
        must_choose = winner and size == 1
        if true_score > top or (chosen and not winner) or (must_choose and not chosen):
            raise ValueError("Inconsistent choice")
        self.n += 1
        self.links += ballot[-1]
        self.admitted += bool(true_score)
        if winner:
            self.winning_sizes[size] += 1
        if size == 0:
            self.abstain += 1
        elif size == 1:
            self.unique_miss += not chosen
            offset = selected * RECORD.size + k * REVERSE.size
            back_score, back, count = REVERSE.unpack_from(reverse, offset)
            if back == q and count == 1:
                if top != back_score:
                    raise ValueError("Reciprocal score mismatch")
                self.mutual_hits += chosen
                self.mutual_misses += not chosen
                if k == 0 and top >= 2**25:
                    self.strict_hits += chosen
                    self.strict_misses += not chosen
        else:
            self.tied_miss += not winner
            self.chosen_with_tie += chosen
        if selected == ballot[1]:
            self.same_choice += 1
        elif chosen:
            self.gained += 1
        elif ballot[1] == correct:
            self.lost += 1

    def check(self, row: dict[str, str]) -> None:
        """Verify counts and tie-neutral credit for an entire cohort."""
        m = self.winning_sizes
        only = m[1]
        split = math.fsum(number / size for size, number in m.items())
        expected = {
            "n": self.n,
            "links": self.links,
            "admitted": self.admitted,
            "proposed": self.n - self.abstain,
            "shared_first": m.total(),
            "ties": m.total() - only + self.tied_miss,
            "tied_correct": m.total() - only,
            "correct": only + self.chosen_with_tie,
            "unique": only + self.unique_miss,
            "unique_correct": only,
            "mutual": self.mutual_hits + self.mutual_misses,
            "mutual_correct": self.mutual_hits,
            "strict": self.strict_hits + self.strict_misses,
            "strict_correct": self.strict_hits,
            "disagreements": self.n - self.same_choice,
            "favor_places": self.lost,
            "favor_this": self.gained,
        }
        for key, value in expected.items():
            if int(row[key]) != value:
                raise ValueError((key, value, row))
        if not math.isclose(split, float(row["split_credit"]), rel_tol=0, abs_tol=1e-6):
            raise ValueError(("split_credit", split, row))


def reports(folder: Path, groups: dict[ReportKey, Totals]) -> None:
    """Visit each complete cohort row exactly once."""
    remaining = groups.copy()
    with (folder / "report.tsv").open(encoding="utf-8") as file:
        for row in csv.DictReader(file, delimiter="\t"):
            if row["group"] == "all":
                key = (row["projection"], row["cohort"], row["from"], row["method"])
                remaining.pop(key).check(row)
    if remaining:
        raise ValueError("Missing cohort reports")


def check_ballots(
    votes: list[bytes],
    context: tuple[str, str],
    groups: dict[ReportKey, Totals],
    addresses: tuple[int, int],
    values: tuple[int, ...],
) -> None:
    """Read the winning set in each direction of the unpaired search."""
    for side, (q, r) in enumerate((addresses, addresses[::-1])):
        ballot = RECORD.unpack_from(votes[side], q * RECORD.size)
        for k, method in enumerate(NAMES):
            group = groups[(*context, SIDES[side], method)]
            group.inspect((q, r), ballot, votes[1 - side], k, values[k])


def projection(
    folder: Path,
    editions: tuple[Source, Source],
    mask: str,
    groups: dict[ReportKey, Totals],
    *,
    capacity: int,
) -> dict[tuple[str, str], Admission]:
    """Verify direct counterpart support and count both directions separately."""
    ordinary, simple = editions
    hidden = mask == "hidden"
    support = {(mask, c): Admission() for c in COHORTS}
    votes = [(folder / "out" / f"{mask}.{side}").read_bytes() for side in SIDES]
    ranks = (folder / "key" / f"{mask}.truth").read_bytes()
    n = len(simple.lines)
    if len(ranks) != n * SCORES.size or any(len(v) != n * RECORD.size for v in votes):
        raise ValueError("Unexpected file size")
    start = simple.first[(simple.part, "same")]
    while start < n:
        block, table = gather(ordinary, simple, start, hidden=hidden, capacity=capacity)
        print(mask, block, len(table), "origins", flush=True)
        census(table, editions, hidden=hidden)
        for pos in block:
            i, j = ordinary.index[pos], simple.index[pos]
            cohort = simple.place(j).cohort
            values = support[(mask, cohort)].scores(
                Passage(ordinary.question(i), hidden=hidden),
                Passage(simple.question(j), hidden=hidden),
                table,
                incoming=pos >= simple.train,
            )
            published = SCORES.unpack_from(ranks, j * SCORES.size)
            if values != published:
                raise ValueError(("Counterpart scores", mask, pos, values, published))
            check_ballots(votes, (mask, cohort), groups, (i, j), values)
        start = block.stop
        del table
    return support


def audit_links(
    part: str, data: Path = DATA, *, capacity: int = MAX_ORIGINS
) -> dict[tuple[str, str], Admission]:
    """Compare all linked scores and aggregate arithmetic against the saved records."""
    folder = data / "align" / part
    check_seals(folder)
    editions = Source(data, part, "en"), Source(data, part, "simple")
    check_pairs(*editions, folder)
    groups = {
        (mask, cohort, side, method): Totals()
        for mask in MASKS
        for cohort in COHORTS
        for side in SIDES
        for method in NAMES
    }
    summary = {}
    for mask in MASKS:
        summary.update(projection(folder, editions, mask, groups, capacity=capacity))
    reports(folder, groups)
    out = folder.parent / "checks"
    out.mkdir(exist_ok=True)
    save(
        out / f"{part}.counterpart.tsv",
        [
            ("mask", "cohort", *(f.name for f in fields(Admission))),
            *((*key, *astuple(g)) for key, g in sorted(summary.items())),
        ],
    )
    print(
        sum(s.pairs for s in summary.values()) * len(NAMES),
        "scores",
        len(groups),
        "reports",
    )
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "part", choices=("train", "calibrate", "dev", "reserve", "test")
    )
    audit_links(parser.parse_args().part)
