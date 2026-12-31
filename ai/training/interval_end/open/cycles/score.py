"""Measure proven cycles, changed endings and retained exact prefixes on the same requests."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.prefix.index import HERE
from ai.training.completion.index import Index
from ai.training.interval_end.open.cycles.ledger import METHODS, cases
from ai.training.interval_end.open.cycles.proof import ACTIONS, rotate
from ai.training.interval_end.open.cycles.survey import (
    DEST,
    PANELS,
    Phases,
    keep,
    read_periods,
)
from ai.training.interval_end.population import document
from ai.training.interval_end.traces import encode

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.interval_end.open.cycles.ledger import Case
    from ai.training.interval_end.open.cycles.proof import Path, Tokens
    from ai.training.interval_end.population import Document


class Event(NamedTuple):
    """A changed ending can arrive at the same cycle again or at a different one."""

    status: str
    changed: bool
    same: bool
    early: bool
    timing: bool
    hits: int
    original: int


type Tally = dict[tuple[str, str], Counter[Event]]


def correct(path: Path, ref: Tokens) -> int:
    """Count a matched paragraph End at every subsequent horizon."""
    for j, t in enumerate(path.through(6)):
        if t != ref[j]:
            return j
        if t == 0:
            return 6
    return 6


def classify(case: Case, ref: Tokens, remaining: int) -> dict[str, Event]:
    """Compare each decision to the unchanged Joint path, reusing identical continuations."""
    joint = case.paths["joint"]
    original = correct(joint, ref)
    prior = rotate(joint.issued[-joint.period :]) if joint.period else ()
    known: dict[Path, Event] = {}
    results = {}
    for name in METHODS:
        path = case.paths[name]
        if path not in known:
            state = path.status()
            changed = path != joint
            same = bool(
                changed and path.period and rotate(path.issued[-path.period :]) == prior
            )
            known[path] = Event(
                state,
                changed,
                same,
                state == "end" and len(path.issued) <= 6,
                state == "end" and len(path.issued) == remaining + 1,
                correct(path, ref),
                original,
            )
        results[name] = known[path]
    return results


def tags(
    doc: Document, case: Case, frequent: Tokens, terms: list[str]
) -> Iterator[str]:
    """Separate supplied cycles from cycles entered after a writing error."""
    q = case.prompt
    line = doc.rows[q.row]
    middle = q.p + 6 <= len(line) and len(doc.rows) <= 10 * q.row < 9 * len(doc.rows)
    if q.sample:
        yield "sample"
        if middle:
            yield "sample/middle"
        if q.given[-1] > 0 and doc.alphabetic[q.row][q.p - 1]:
            yield "sample/known"
    if not case.cycle:
        return
    cycle = case.cycle
    kind = "words" if any(terms[t].isalpha() for t in cycle.sequence) else "marks"
    mass = "frequent" if rotate(cycle.sequence) == frequent else "rest"
    if q.sample:
        yield "loop"
        yield "loop/" + kind
        yield "loop/" + mass
        if cycle.at < 6:
            yield "loop/early"
        if tuple(line[q.p : q.p + cycle.at]) == case.paths["joint"].issued[: cycle.at]:
            yield "loop/reached"
    if case.visible:
        yield "visible"
        yield "visible/" + kind
        yield "visible/" + mass
        if middle:
            yield "visible/middle"
            yield "visible/middle/" + kind
        if case.support["before"].supported:
            yield "visible/supported"
            yield "visible/supported/" + kind


def tally(data: Counter[Event]) -> dict[str, int]:
    """Keep paired wins and losses as well as overall exact comparisons."""
    result = {
        "n": data.total(),
        "changed": sum(n for e, n in data.items() if e.changed),
        **{
            status: sum(n for e, n in data.items() if e.status == status)
            for status in ("cycle", "end", "abstain", "open")
        },
        "same": sum(n for e, n in data.items() if e.same),
        "other": sum(
            n
            for e, n in data.items()
            if e.status == "cycle" and e.changed and not e.same
        ),
        "early": sum(n for e, n in data.items() if e.early),
        "timing": sum(n for e, n in data.items() if e.timing),
    }
    for depth in (1, 2, 3, 6):
        result[f"hit{depth}"] = sum(n for e, n in data.items() if e.hits >= depth)
        result[f"win{depth}"] = sum(
            n for e, n in data.items() if e.hits >= depth > e.original
        )
        result[f"loss{depth}"] = sum(
            n for e, n in data.items() if e.original >= depth > e.hits
        )
    return result


def evidence(case: Case, target: Counter[str]) -> None:
    """Keep distinct failures of support, unchanged winners and unsupported forced Ends."""
    cycle = case.cycle
    if not cycle:
        return
    target["n"] += 1
    target["visible"] += cycle.at == 0
    target["prior"] += cycle.before > 0
    target["end_seen"] += case.support["cycle"].ends > 0
    for name in ACTIONS:
        if name in {"shift", "after"} and case.paths["cycle"] != case.paths["joint"]:
            continue
        candidate = case.support[name]
        target[name + "_n"] += 1
        target[name + "_seen"] += candidate.total > 0
        target[name + "_supported"] += candidate.supported
        target[name + "_different"] += case.paths[name] != case.paths["joint"]
    target["before_cycle"] += case.paths["before"] != case.paths["cycle"]
    target["before_inside"] += case.paths["before"] != case.paths["inside"]
    target["after_shift"] += case.paths["after"] != case.paths["shift"]


class Score:
    """Count outcomes per group and volume, preserving all unsuccessful attempts."""

    def __init__(self, panel: str) -> None:
        """Read only the development phases known at generation time."""
        self.folder = DEST / panel
        self.panel = panel
        self.periods = read_periods()
        self.phases = Phases(self.periods)
        self.table = Index(HERE)
        self.total: Tally = defaultdict(Counter)
        self.support: dict[str, Counter[str]] = defaultdict(Counter)
        self.shapes: dict[tuple[str, str], Counter[Tokens]] = defaultdict(Counter)

    def book(self, name: str, counts: list[int]) -> None:
        """Join a checked ledger to real continuations only after generation."""
        doc = document(self.table, name)
        for case in cases(self.panel, doc, self.phases, counts):
            q = case.prompt
            line = doc.rows[q.row]
            ref = (*line[q.p : q.p + 6], 0)
            outcomes = classify(case, ref, len(line) - q.p)
            for label in tags(doc, case, self.periods[0], self.table.words):
                for key, event in outcomes.items():
                    self.total[(label, key)][event] += 1
                    if label in {"sample", "visible", "visible/words"}:
                        self.total[(label + "/" + name, key)][event] += 1
                if label in {
                    "sample",
                    "visible",
                    "visible/words",
                    "loop/words",
                    "loop/marks",
                }:
                    evidence(case, self.support[label])
                    for key, path in case.paths.items():
                        if path.period:
                            self.shapes[(label, key)][
                                rotate(path.issued[-path.period :])
                            ] += 1

    def save(self) -> None:
        """Expose exact comparisons, mechanisms and total traffic into each cycle."""
        with (self.folder / "summary.tsv").open("w", encoding="utf-8") as out:
            print("group", "rule", *tally(Counter()), sep="\t", file=out)
            for (group, name), stats in sorted(self.total.items()):
                print(group, name, *tally(stats).values(), sep="\t", file=out)
        with (self.folder / "support.tsv").open("w", encoding="utf-8") as out:
            fields = sorted({k for data in self.support.values() for k in data})
            print("group", *fields, sep="\t", file=out)
            for group, data in sorted(self.support.items()):
                print(group, *(data[key] for key in fields), sep="\t", file=out)
        with (self.folder / "periods.tsv").open("w", encoding="utf-8") as out:
            print("group", "rule", "count", "period", "tokens", sep="\t", file=out)
            for (group, name), shapes in sorted(self.shapes.items()):
                for c, n in shapes.most_common():
                    print(group, name, n, len(c), encode(list(c)), sep="\t", file=out)


def run(panel: str) -> None:
    """Check the file list and each sampled book against the overlap screen."""
    entries = (DEST / panel / "requests.tsv").read_text(encoding="utf-8").splitlines()
    names = keep(panel)
    if [row.split()[0] for row in entries] != names:
        raise ValueError("Incomplete requests")
    score = Score(panel)
    for row in entries:
        name, *counts = row.split()
        score.book(name, list(map(int, counts)))
    score.save()


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("panel", choices=("dev", *PANELS))
    run(cli.parse_args().panel)
