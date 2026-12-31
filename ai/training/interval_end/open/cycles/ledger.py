"""Verify the periodic future, intervention location and trial population before scoring."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from ai.training.interval_end.observations import ABSTAIN
from ai.training.interval_end.open.cycles.proof import (
    ACTIONS,
    LENGTH,
    RULES,
    Column,
    Path,
    turn,
)
from ai.training.interval_end.open.cycles.survey import DEST, requests
from ai.training.interval_end.open.write import LIMIT
from ai.training.interval_end.traces import decode

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.interval_end.open.cycles.proof import Tokens, Turn
    from ai.training.interval_end.open.cycles.survey import Opening, Phases
    from ai.training.interval_end.population import Document

METHODS = (*RULES, "refuse", "end", *ACTIONS)


class Case(NamedTuple):
    """All methods receive the same prefix and the same first cycle when intervening."""

    prompt: Opening
    visible: bool
    cycle: Turn | None
    paths: dict[str, Path]
    support: dict[str, Column]


def check(given: Tokens, path: Path, changed: int = -1) -> None:
    """Require the first repeated complete input after any one changed decision."""
    seq = path.issued
    if not seq or len(seq) > LENGTH or not -1 <= changed < len(seq):
        raise ValueError("Invalid length")
    if any(t <= 0 for t in seq[:-1]) or (seq[-1] not in {ABSTAIN, 0} and seq[-1] < 0):
        raise ValueError("Invalid output")
    if not path.period and len(seq) < LENGTH and seq[-1] > 0:
        raise ValueError("Stopped before a decision")
    history = given + seq
    first = len(given) + changed + 1
    last = len(history)
    states: dict[Tokens, int] = {}
    for k in range(first, last + 1):
        state = history[max(0, k - LIMIT) : k]
        if state in states:
            if k != last or k - states[state] != path.period or seq[-1] <= 0:
                raise ValueError("Incorrect certificate")
            return
        states[state] = k
    if path.period:
        raise ValueError("No repeated state")


def read(field: str, q: Opening, base: Path | None = None, changed: int = -1) -> Path:
    """Check each distinct generated path exactly once."""
    if field == "=":
        if not base:
            raise ValueError("Missing Joint path")
        return base
    period, *issued = decode(field)
    result = Path(tuple(issued), period)
    check(q.given, result, changed)
    return result


def verify(cycle: Turn, columns: dict[str, Column], paths: dict[str, Path]) -> None:
    """Derive the licensed token from counts and compare it to each actual path."""
    j, c = cycle.at, cycle.sequence
    joint = paths["joint"]
    first = paths["cycle"].issued[j]
    later = first == c[0]
    for name in ACTIONS:
        revised = paths[name]
        if name in {"shift", "after"} and not later:
            if revised != paths["cycle"]:
                raise ValueError("Shift despite earlier change")
            continue
        at = j + int(name in {"shift", "after"})
        if name == "after":
            spare = paths["shift"].through(at + 1)[at]
        elif name in {"before", "inside"}:
            spare = first
        else:
            spare = joint.through(at + 1)[at]
        col = columns[name]
        if col.supported and (col.total < 8 or col.hits < 2 or col.token < 0):
            raise ValueError("Insufficient support")
        selected = col.token if col.supported else spare
        if revised.through(at + 1) != (*joint.through(at), selected):
            raise ValueError("Unlicensed change")
        if selected == joint.through(at + 1)[at] and revised != joint:
            raise ValueError("Unchanged choice should preserve the original path")
    if cycle.before == c[-1] and paths["before"] != paths["inside"]:
        raise ValueError("Identical alignments gave different answers")


def complete(q: Opening, joint: Path, cells: list[str], *, visible: bool) -> Case:
    """Construct the two stopping controls at the same first available position."""
    paths = {"joint": joint}
    fields = iter(cells)
    for name in RULES:
        if name != "joint":
            paths[name] = read(next(fields), q, joint)
    columns = {}
    cycle = turn(q.given, joint) if joint.period else None
    if cycle:
        j = cycle.at
        paths["end"] = Path((*joint.issued[:j], 0))
        paths["refuse"] = Path((*joint.issued[:j], ABSTAIN))
        for name in ACTIONS:
            t, hits, n, ends, good = decode(next(fields))
            columns[name] = Column(t, hits, n, ends, bool(good))
            forward = name in {"shift", "after"} and paths["cycle"] == joint
            paths[name] = read(next(fields), q, joint, j + int(forward))
        verify(cycle, columns, paths)
    else:
        paths.update(dict.fromkeys(("end", "refuse", *ACTIONS), joint))
    if list(fields):
        raise ValueError("Extra predictions")
    return Case(q, visible, cycle, paths, columns)


def cases(
    panel: str, doc: Document, phases: Phases, expected: list[int]
) -> Iterator[Case]:
    """Cover every visible trigger and reject discrepancies between the two inventories."""
    sample = possible = visible = 0
    with (DEST / panel / (doc.name + ".txt")).open(encoding="utf-8") as stream:
        for q, line in zip(requests(doc, phases), stream, strict=True):
            row, p, raw, *fields = line.split()
            if (int(row), int(p)) != (q.row, q.p):
                raise ValueError("Different prefix")
            joint = read(raw, q)
            natural = phases.visible(q, joint)
            sample += q.sample
            possible += q.candidate
            visible += natural
            if natural or q.sample:
                yield complete(q, joint, fields, visible=natural)
            elif fields:
                raise ValueError("Unexpected extension")
    n = sum(max(0, len(line) - 3) for line in doc.rows)
    if expected != [n, sample, possible, visible]:
        raise ValueError("Request totals disagree")
