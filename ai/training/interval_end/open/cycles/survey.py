"""Seal systematic and naturally supplied cycle requests without using the next token."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.overlap import coverage
from ai.training.interval_end.after.evidence import Memory
from ai.training.interval_end.after.panel import ordered
from ai.training.interval_end.collect import books
from ai.training.interval_end.observations import Columns
from ai.training.interval_end.open.cycles.proof import (
    ACTIONS,
    JOINT,
    RULES,
    Runner,
    rotate,
    turn,
)
from ai.training.interval_end.open.scan import DEST as BASE
from ai.training.interval_end.open.write import LIMIT, Writer
from ai.training.interval_end.overlap import Scan, screened
from ai.training.interval_end.population import document
from ai.training.interval_end.traces import decode, encode

if TYPE_CHECKING:
    from collections.abc import Iterator
    from typing import TextIO

    from ai.training.interval_end.open.cycles.proof import Column, Path, Tokens
    from ai.training.interval_end.population import Document


DEST = BASE / "cycles"
PANELS = ("seventh", "eighth")
START = 1536
SIZE = 256
STRIDE = 64


def group(panel: str) -> list[str]:
    """Advance beyond the six earlier panels in the same digest order."""
    if panel == "dev":
        return screened(panel)
    first = START + SIZE * PANELS.index(panel)
    return ordered()[first : first + SIZE]


def keep(panel: str) -> list[str]:
    """Require the same long-passage checks as before."""
    if panel == "dev":
        return group(panel)
    files = (DEST / panel / "screen.tsv").read_text(encoding="utf-8").splitlines()
    if [s.split()[0] for s in files] != group(panel):
        raise ValueError("Incomplete screening")
    return [
        b for b, c, m in (s.split() for s in files) if int(c) < 1000 and int(m) < 256
    ]


def screen() -> None:
    """Include the earlier excluded books in the screen against repeated passages."""
    scan = Scan()
    for split, book, *_ in books():
        if split in {"dev", "test"}:
            scan.add(scan.read(book))
    for book in ordered()[:START]:
        scan.add(scan.read(book))
    for panel in PANELS:
        folder = DEST / panel
        folder.mkdir(parents=True, exist_ok=True)
        with (folder / "screen.tsv").open("w", encoding="utf-8") as stream:
            for name in group(panel):
                ws = scan.read(name)
                spans = scan.find([scan.ids.get(w, -1) for w in ws])
                print(
                    name,
                    coverage(spans, 0),
                    max((row[2] for row in spans), default=0),
                    sep="\t",
                    file=stream,
                )
                scan.add(ws)
        print(panel, len(keep(panel)), "retained", flush=True)


class Phases:
    """Locate every rotation of every period found on the development sample."""

    def __init__(self, periods: list[Tokens]) -> None:
        """Look up a possible Collection by its last visible Mass and width."""
        self.terms: set[Tokens] = set()
        self.widths: dict[int, set[int]] = defaultdict(set)
        for c in periods:
            for i in range(len(c)):
                key = c[i:] + c[:i]
                self.widths[key[-1]].add(len(key))
                self.terms.add(key)

    def present(self, line: list[int], p: int) -> bool:
        """Read at most the last 15 visible tokens."""
        if line[p - 1] not in self.widths:
            return False
        return any(
            w <= p and tuple(line[p - w : p]) in self.terms
            for w in self.widths[line[p - 1]]
        )

    def visible(self, q: Opening, path: Path) -> bool:
        """Require that every future decision rotates the supplied suffix indefinitely."""
        if not q.candidate or not path.period:
            return False
        cycle = turn(q.given, path)
        return cycle.at == 0 and cycle.sequence in self.terms


class Opening(NamedTuple):
    """Only the prefix and the observable selection facts enter the writer."""

    row: int
    p: int
    given: Tokens
    sample: bool
    candidate: bool


def requests(doc: Document, phases: Phases) -> Iterator[Opening]:
    """Select the first and every 64th position in each book, plus supplied candidates."""
    i = 0
    for row, line in enumerate(doc.rows):
        for p in range(4, len(line) + 1):
            sample = i % STRIDE == 0
            i += 1
            candidate = phases.present(line, p)
            if sample or candidate:
                yield Opening(
                    row, p, tuple(line[max(0, p - LIMIT - 1) : p]), sample, candidate
                )


def discover(w: Runner) -> None:
    """Reserve development cycles with no reference to correctness or later books."""
    empty = Phases([])
    counts: Counter[Tokens] = Counter()
    for name in group("dev"):
        doc = document(w.writer.c.table, name)
        for q in requests(doc, empty):
            path = w.run(q.given)
            if 0 < path.period <= LIMIT:
                counts[rotate(path.issued[-path.period :])] += 1
    DEST.mkdir(parents=True, exist_ok=True)
    with (DEST / "periods.tsv").open("w", encoding="utf-8") as stream:
        for c, n in counts.most_common():
            print(n, encode(list(c)), sep="\t", file=stream)
    print(len(counts), "periods", counts.total(), "cycles", flush=True)


def read_periods() -> list[Tokens]:
    """Load the entire development list in decreasing order of observed count."""
    data = (DEST / "periods.tsv").read_text(encoding="utf-8")
    return [tuple(decode(s.split()[1])) for s in data.splitlines()]


def output(path: Path, joint: Path | None = None) -> str:
    """Use a single marker when the whole path agrees with Joint."""
    return "=" if path == joint else encode([path.period, *path.issued])


def observation(c: Column) -> str:
    """Record the strongest observed token even when its support is insufficient."""
    return encode([c.token, c.hits, c.total, c.ends, int(c.supported)])


def record(stream: TextIO, w: Runner, phases: Phases, q: Opening) -> bool:
    """Keep the proof or complete unsuccessful path for every candidate."""
    path = w.run(q.given)
    visible = phases.visible(q, path)
    fields = [str(q.row), str(q.p), output(path)]
    if q.sample or visible:
        fields.extend(
            output(w.run(q.given, i), path) for i in range(len(RULES)) if i != JOINT
        )
        if path.period:
            suggestions = w.repair(q.given, path, turn(q.given, path))
            for name in ACTIONS:
                option = suggestions[name]
                fields.extend((observation(option.column), output(option.path, path)))
    print(*fields, sep="\t", file=stream)
    return visible


def write(w: Runner, panel: str) -> None:
    """Write each ledger before matching against any reference suffix."""
    phases = Phases(read_periods())
    folder = DEST / panel
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "requests.tsv").open("w", encoding="utf-8") as ledger:
        for name in keep(panel):
            doc = document(w.writer.c.table, name)
            all_count = sum(max(0, len(line) - 3) for line in doc.rows)
            sample = possible = visible = 0
            with (folder / (name + ".txt")).open("w", encoding="utf-8") as stream:
                for q in requests(doc, phases):
                    sample += q.sample
                    possible += q.candidate
                    visible += record(stream, w, phases, q)
            print(name, all_count, sample, possible, visible, sep="\t", file=ledger)
            print(name, all_count, sample, possible, visible, len(w.source), flush=True)


if __name__ == "__main__":
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("panel", choices=("dev", "screen", *PANELS))
    panel = cmd.parse_args().panel
    if panel == "screen":
        screen()
    else:
        writer = Runner(Writer(Memory(Columns())))
        if panel == "dev":
            discover(writer)
        write(writer, panel)
