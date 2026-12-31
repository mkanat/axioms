"""Join self-supplied openings to the issued and reference continuation at six."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.unpaired.write.reference import Question, evaluation
from ai.training.editions.unpaired.write.run import FIELDS, HEADER
from ai.training.editions.write.run import END, WIDE

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.editions.unpaired.write.reference import Row
    from ai.training.editions.unpaired.write.run import Job
    from ai.training.editions.write.run import Seq

COLUMNS = "base_x base_y take length reset_x reset_y literal_x literal_y anchor_x anchor_y full reset pinned literal delay hide neighbor"


def complete(raw: str) -> Seq:
    """Every emitted continuation must have one End in terminal position."""
    words = tuple(raw.split())
    if not words or words[-1] != END or END in words[:-1]:
        raise ValueError("Expected exactly one terminal End")
    return words


class Origin(NamedTuple):
    """Retain old and new positions separately from the matched Masses."""

    x: int
    y: int
    take: int
    length: int
    reset_x: int
    reset_y: int
    literal_x: int
    literal_y: int
    anchor_x: int
    anchor_y: int


@dataclass(frozen=True)
class Self:
    """A complete start and four alternative continuations after the first six."""

    origin: Origin
    full: Seq
    reset: Seq
    pinned: Seq
    literal: Seq
    delay: Seq
    hide: Seq = ()
    neighbor: Seq = ()

    @property
    def prefix(self) -> Seq:
        """Keep the six generated positions or an empty tuple on early End."""
        return self.full[:WIDE] if len(self.full) > WIDE else ()

    @property
    def kept(self) -> Seq:
        """Read the uninterrupted continuation, possibly just End."""
        return self.full[WIDE:]

    def distant(self, x: Seq) -> bool:
        """Locate the last matched source position beyond the six forward columns."""
        o = self.origin
        p = o.anchor_x - 1
        return (
            o.x + WIDE <= p < len(x) - 1
            and 0 < o.anchor_y <= WIDE
            and x[p] == self.prefix[o.anchor_y - 1]
        )

    @classmethod
    def read(cls, raw: str) -> Self:
        """Verify the boundary and fixed-origin controls on receipt."""
        fields = raw.removesuffix("\n").split("\t")
        if len(fields) != len(COLUMNS.split()):
            raise ValueError("Expected all origin fields and continuations")
        o = Origin(*map(int, fields[:10]))
        full = complete(fields[10])
        if len(full) <= WIDE:
            if any(i != -1 for i in o) or any(fields[11:]):
                raise ValueError("Unexpected attempt after an early stop")
            return cls(o, full, (), (), (), ())
        reset, pinned, literal, delay = map(complete, fields[11:15])
        if min(o) < 0 or not o.y <= WIDE < o.y + o.length or not o.take:
            raise ValueError("Inconsistent recorded position")
        if o.y == WIDE and (pinned != full[WIDE:] or delay != reset):
            raise ValueError("Changed writing at an unchanged boundary")
        if (o.x, o.y) == (o.reset_x, o.reset_y) and reset != pinned:
            raise ValueError("Inconsistent responses from the same origin")
        if o.y < WIDE:
            width = o.y + o.length - WIDE
            if delay[:width] != full[WIDE : WIDE + width]:
                raise ValueError("Did not finish the partial exchange")
        if any(fields[15:]):
            hide, neighbor = map(complete, fields[15:])
            return cls(o, full, reset, pinned, literal, delay, hide, neighbor)
        return cls(o, full, reset, pinned, literal, delay)


class Example(NamedTuple):
    """All forecast variants of one row for a single pairing condition."""

    question: Question
    own: Self
    given: Seq


def main_ledger(job: Job, name: str) -> dict[tuple[int, int], tuple[Seq, bool, bool]]:
    """Read the Start and six-position Strong answers from the main comparison."""
    selected = {}
    with (
        (job.out.parent / (name + ".tsv")).open(encoding="utf-8") as ledger,
        (job.root / "positions.tsv").open(encoding="utf-8") as positions,
    ):
        if ledger.readline() != HEADER:
            raise ValueError("Unexpected header in main outputs")
        for raw, address in zip(ledger, positions, strict=True):
            i, k, clear, novel = map(int, address.split("\t"))
            if k > WIDE:
                break
            if k in {0, WIDE}:
                fields = raw.split("\t")
                if int(fields[0]) != k or (i, k) in selected:
                    raise ValueError("Unexpected main ledger opening")
                selected[(i, k)] = (
                    complete(fields[len(FIELDS)]),
                    bool(clear),
                    bool(novel),
                )
    return selected


def read(job: Job, name: str, rows: dict[int, Row]) -> Iterator[tuple[int, Example]]:
    """Cross-check generated text at Start and at identical six-position openings."""
    main = main_ledger(job, name)
    starts = [i for i, k in main if k == 0]
    if set(rows) != set(starts):
        raise ValueError("Missing start")
    with (
        job.ledger(name).open(encoding="utf-8") as ledger,
        (job.out / "starts.tsv").open(encoding="utf-8") as prompts,
    ):
        if ledger.readline().split() != COLUMNS.split():
            raise ValueError("Unexpected resumption header")
        for i, raw, line in zip(starts, ledger, prompts, strict=True):
            own = Self.read(raw)
            row = rows[i]
            if line != " ".join(row.x) + "\t\n" or own.full != main[(i, 0)][0]:
                raise ValueError("Start forecasts differ")
            if own.distant(row.x) != bool(own.hide):
                raise ValueError("Missing or unexpected distant intervention")
            if len(row.y) < WIDE:
                continue
            given, clear, novel = main[(i, WIDE)]
            if own.prefix == row.y[:WIDE] and own.reset != given:
                raise ValueError("Reset disagrees with the main six-position response")
            if len(row.y) >= 2 * WIDE:
                yield i, Example(Question(row, WIDE, clear, novel), own, given)


def conditions(job: Job) -> dict[str, dict[int, Example]]:
    """Align rows across conditions regardless of which wrote six positions."""
    rows = evaluation(job.root / "evaluation.tsv")
    group = {name: dict(read(job, name, rows)) for name in job.conditions}
    if any(set(rs) != set(group[job.conditions[0]]) for rs in group.values()):
        raise ValueError("Different eligibility across conditions")
    return group
