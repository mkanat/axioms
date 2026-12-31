"""Replace only the assigned training positions in the original initials writer."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.initials.collect import compress
from ai.training.initials.discover import WORK as PRIMARY
from ai.training.initials.inventory import following
from ai.training.initials.realign.grid import load
from ai.training.initials.realign.paths import WORK
from ai.training.initials.scan import examples
from ai.training.initials.score import Comparison, records
from ai.training.initials.write import EMPTY, Choice, Lookup, Reading
from ai.training.initials.write import load as original

if TYPE_CHECKING:
    from ai.training.initials.collect import Words
    from ai.training.initials.realign.grid import Rows
    from ai.training.initials.score import Row
    from ai.training.initials.write import Table


WRITERS = (
    "near",
    "far",
    "caps",
    "keep",
    "both",
    "of",
    "single",
    "once",
    "cross",
    "previous",
    "later",
    "fresh",
    "forward",
)
MODES = ("given", "z.revised", "z.prefer", "pair.revised", "pair.prefer", "pair.fixed")
CONTRAST = (
    ("cross", "keep"),
    ("cross", "of"),
    ("cross", "once"),
    ("later", "cross"),
    ("later", "previous"),
    ("forward", "fresh"),
)
type Winners = dict[str, Table]


def winners(counts: Rows) -> Table:
    """Use exactly the parent count and lexical tie order with each assignment."""
    rows: dict[str, Counter[str]] = defaultdict(Counter)
    for (shape, mask), n in counts.items():
        rows[shape][mask] = n
    out = {}
    for shape, column in rows.items():
        largest = max(column.values())
        out[shape] = Choice(
            column.total(), largest, min(m for m, n in column.items() if n == largest)
        )
    return out


def restore() -> Winners:
    """Prove exact recovery of every original winner before asking for continuations."""
    tables = {w: winners(load("write-" + w)) for w in WRITERS}
    if tables["near"] != original(PRIMARY / "revised.mask", None):
        raise ValueError("Original count or lexical winner differs")
    return tables


class Gate(NamedTuple):
    """Keep the parent literal alternative, its denominator and last-word filter fixed."""

    baseline: Choice
    allowed: bool

    @classmethod
    def from_reading(cls, r: Reading, span: str) -> Gate:
        """Consult any original alignable row with that ending."""
        exact = r.literal(span)
        baseline = exact if exact.support else r.find("revised", span)
        prior = r.find("one", span)
        word = r.find("one", "mask")
        return cls(
            baseline,
            prior.support > 0 and word.support > 0 and word.total > prior.support,
        )


class Generated(NamedTuple):
    """Keep one projected spelling and the four decisions made before seeing the answer."""

    text: str
    first: bool
    first_checked: bool
    pair: bool
    pair_checked: bool

    def compact(self) -> str:
        """Record each switch, including switches that preserve the literal text."""
        return self.text + "".join("1" if k else "0" for k in self[1:])

    @classmethod
    def parse(cls, s: str) -> Generated:
        """Decode a saved decision."""
        return cls(s[:-4], s[-4] == "1", s[-3] == "1", s[-2] == "1", s[-1] == "1")

    def outputs(self, z: str, pair: str, *, old: bool) -> tuple[str, ...]:
        """Use the previous checked pair switch when a projection is available."""
        two = self.text + " )"
        return (
            self.text,
            self.text if self.first else z,
            self.text if self.first_checked else z,
            two if self.pair else pair,
            two if self.pair_checked else pair,
            two if old and self.text else pair,
        )


def propose(prior: Words, winner: Choice, total: int, z: Gate, pair: Gate) -> Generated:
    """Test the same occurrence shares after one change of training positions."""
    text = compress(prior, winner.text)
    candidate = Choice(total, winner.support, text) if text else EMPTY
    a = candidate.beats(z.baseline)
    b = candidate.beats(pair.baseline)
    return Generated(text, a, a and z.allowed, b, b and pair.allowed)


def opening(prior: Words, lookup: Lookup, tables: Winners) -> tuple[str, ...]:
    """Receive only the tokens before an opening parenthesis."""
    r = Reading(prior, lookup)
    z = Gate.from_reading(r, "z")
    pair = Gate.from_reading(r, "pair")
    key = r.columns["revised"]
    total = r.find("revised", "z").total
    outputs = tuple(
        propose(prior, table.get(key, EMPTY), total, z, pair).compact()
        for table in tables.values()
    )
    return z.baseline.text, pair.baseline.text, *outputs


def write(split: str) -> None:
    """Seal all answers by coordinate. The scorer reads the author's text later."""
    tables = restore()
    lookup = Lookup.prepare(e.prior for e in examples(split))
    with (WORK / f"{split}.writing").open("w", encoding="utf-8") as file:
        file.write("\t".join(("row", "column", "z", "pair", *tables)) + "\n")
        for e in examples(split):
            out = opening(e.prior, lookup, tables)
            file.write("\t".join((str(e.row), str(e.column), *out)) + "\n")


def replay(line: str, record: Row) -> dict[str, Generated]:
    """Verify every opening, literal alternative, original prediction and switch."""
    row, col, z, pair, *cols = line.rstrip("\n").split("\t")
    if (int(row), int(col)) != (record.example.row, record.example.column):
        raise ValueError("Location mismatch")
    result = {w: Generated.parse(s) for w, s in zip(WRITERS, cols, strict=True)}
    near = result["near"]
    out = record.outputs
    if (z, pair) != (out["z.literal"], out["pair.literal"]):
        raise ValueError("Literal mismatch")
    expected = (out["revised"], *(out[m] for m in MODES[1:-1]), out["pair.prefer"])
    if near.outputs(z, pair, old=near.pair_checked) != expected:
        raise ValueError("Baseline mismatch")
    for label, flag in zip(
        ("z.#use", "z.#prefer", "pair.#use", "pair.#prefer"), near[1:], strict=True
    ):
        if (out[label] == "1") != flag:
            raise ValueError("Original switch mismatch")
    return result


class Tally:
    """Compare exact predictions and signed page differences on fixed denominators."""

    def __init__(self) -> None:
        """Keep every trial, including opportunities with no initial form."""
        self.n: Counter[str] = Counter()
        self.right: dict[str, Counter[str]] = defaultdict(Counter)
        self.writes: dict[str, Counter[str]] = defaultdict(Counter)
        self.relative: dict[tuple[str, str, str], Comparison] = defaultdict(Comparison)

    def count(
        self,
        name: str,
        page: str,
        goal: str,
        outputs: dict[str, str],
        switches: dict[str, bool],
    ) -> None:
        """Count all opportunities, then tabulate paired differences for each target."""
        self.n[name] += 1
        for w, t in outputs.items():
            self.right[name][w] += t == goal
            self.writes[name][w] += switches[w]
            if t != outputs["near"]:
                self.relative[(name, w, "near")].add(page, t, outputs["near"], goal)
        if name in MODES:
            for a, b in CONTRAST:
                if outputs[a] != outputs[b]:
                    self.relative[(name, a, b)].add(page, outputs[a], outputs[b], goal)

    def add(self, row: Row, written: dict[str, Generated]) -> None:
        """Use passages and spelling checks only for reporting."""
        old = written["near"].pair_checked
        z = row.outputs["z.literal"]
        pair = row.outputs["pair.literal"]
        options = {k: v.outputs(z, pair, old=old) for k, v in written.items()}
        e = row.example
        first = following(e.later, 1)
        two = following(e.later, 2)
        answers = (e.answer(), first, first, two, two, two)
        for i, (m, goal) in enumerate(zip(MODES, answers, strict=True)):
            if not goal:
                continue
            output = {k: cols[i] for k, cols in options.items()}
            switches = {
                k: (bool(v[i]) if i < 5 else bool(old and v.text))
                for k, v in written.items()
            }
            self.count(m, row.location.page, goal, output, switches)
            if m in {"given", "pair.prefer"}:
                if "of" not in e.prior[-10:]:
                    self.count(
                        m + ".outside_of", row.location.page, goal, output, switches
                    )
                if e.answer() and e.answer()[0] != "O":
                    self.count(m + ".no_O", row.location.page, goal, output, switches)
                for g in (
                    "form",
                    "aligned",
                    "folded",
                    "fresh",
                    "clear",
                    "body",
                    "start",
                ):
                    if g in row.location.groups or (
                        g == "aligned"
                        and e.answer()
                        and "unaligned" not in row.location.groups
                    ):
                        self.count(
                            m + "." + g, row.location.page, goal, output, switches
                        )

    def report(self) -> None:
        """Report net changes and the range after removing any one changed page."""
        print("condition n", *WRITERS)
        for name, n in self.n.items():
            print(name, n, *(self.right[name][w] for w in WRITERS))
            if name in MODES:
                print(name + ".used", n, *(self.writes[name][w] for w in WRITERS))
        print(
            "condition method versus changed won lost net pages+ pages0_changed pages- omit_min omit_max"
        )
        for keys, comparison in sorted(self.relative.items()):
            print(*keys, *comparison.totals())


def score(split: str) -> None:
    """All comparisons are made after the complete file is written."""
    summary = Tally()
    with (WORK / f"{split}.writing").open(encoding="utf-8") as file:
        if tuple(file.readline().split()[4:]) != WRITERS:
            raise ValueError("Unexpected treatments")
        for line, row in zip(file, records(split), strict=True):
            summary.add(row, replay(line, row))
    summary.report()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--score", action="store_true")
    args = parser.parse_args()
    (score if args.score else write)(args.split)
