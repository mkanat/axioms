"""Reconstruct successful new passages and check for single-Mass replacements."""

from __future__ import annotations

import csv
import subprocess
from bisect import bisect_left
from collections import Counter, defaultdict
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.combined.chains.run import HORIZONS, parse, records
from ai.training.prose.combined.chains.verify import References, numbers
from ai.training.prose.run import compile_program

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.combined.chains.run import Case

QUERY = Struct("<4I")
AREAS = ("all", "clear", "letters80", "both")
PARTS = ("hits", "two", "three", "four_plus", "largest6", "largest80", "sum_largest")
CHANGES = (
    "hits",
    "any",
    "training",
    "earlier",
    "prefix",
    "first",
    "internal",
    "last",
    "multiple",
    "none",
    "none_articles",
    "none_disjoint",
    *(f"p{i}" for i in range(1, 13)),
)


class Question(NamedTuple):
    """One distinct requested interval, keeping every writer who got it right."""

    n: int
    row: int
    visible: int
    h: int
    writers: tuple[str, ...]


def questions(case: Case) -> Iterator[Question]:
    """Ask only about passages already verified as exact and new."""
    for row in records(case.out / "events.tsv"):
        seen = max(int(row[k]) for k in ("training", "earlier", "prefix"))
        won = {
            k: int(v.partition(".")[0])
            for k, v in row.items()
            if k.endswith(("_1", "_6"))
        }
        for h in HORIZONS:
            if h < 12 or seen >= h:
                continue
            writers = tuple(k for k, v in won.items() if v >= h)
            if not writers:
                break
            yield Question(
                int(row["number"]), int(row["row"]), int(row["visible"]), h, writers
            )


def searches(case: Case, stage: Path) -> Path:
    """Write all lengths before running the independent twelve-position check."""
    inputs = stage / "queries"
    with inputs.open("wb") as stream:
        for q in questions(case):
            stream.write(QUERY.pack(q.n, q.row, q.visible, q.h))
    program = compile_program("combined/chains/pieces")
    output = stage / "piece_rows.tsv"
    subprocess.run(
        [
            program,
            case.root,
            case.split,
            "pilot" if case.pilot else "full",
            inputs,
            output,
        ],
        check=True,
    )
    return output


class Counts:
    """Summaries for one writer, horizon and screen."""

    def __init__(self) -> None:
        """Count distinct articles and disjoint successes among residual cases."""
        self.totals: Counter[str] = Counter()
        self.last = -1
        self.next = 0

    def record(self, q: Question, page: int, r: dict[str, str]) -> None:
        """Separate prefixes, suffixes and all other possible changed positions."""
        value = self.totals
        value["hits"] += 1
        pieces = int(r["parts"])
        longest = int(r["largest"])
        value["two" if pieces == 2 else "three" if pieces == 3 else "four_plus"] += 1
        value["largest6"] += longest >= 6
        value["largest80"] += 5 * longest >= 4 * q.h
        value["sum_largest"] += longest
        if q.h != 12:
            return
        t, e, p = int(r["T"]), int(r["E"]), int(r["P"])
        supported = t | e | p
        value["any"] += bool(supported)
        value["training"] += bool(t)
        value["earlier"] += bool(e)
        value["prefix"] += bool(p)
        value["first"] += bool(supported & 1)
        value["last"] += bool(supported & 2048)
        value["internal"] += bool(supported & 2046)
        value["multiple"] += supported.bit_count() > 1
        for i in range(12):
            value[f"p{i + 1}"] += bool(supported & (1 << i))
        if not supported:
            value["none"] += 1
            value["none_articles"] += self.last != page
            self.last = page
            if q.n >= self.next:
                value["none_disjoint"] += 1
                self.next = q.n + 12


class Audit:
    """Read representatives at the exact location of each claimed template."""

    def __init__(self, case: Case) -> None:
        """Open all source files read-only after the choices and counts exist."""
        self.ref = References(case)
        self.train = numbers(case.training / "text")
        self.screen = numbers(case.table("overlap", "rows"))
        self.alpha = (case.text / "letters").read_bytes()
        self.counts: defaultdict[tuple[str, int, str], Counts] = defaultdict(Counts)

    def witness(self, q: Question, row: dict[str, str], words: tuple[int, ...]) -> None:
        """Check the original IDs and location of the recorded positive example."""
        first = self.ref.starts[q.row]
        article = bisect_left(self.ref.pages, self.ref.pages[q.row])
        begin = self.ref.starts[article]
        for source in ("T", "E", "P"):
            mask = int(row[source])
            p = int(row[source.lower() + "_site"])
            if not mask:
                if p:
                    raise ValueError("Site without a verified template")
                continue
            if source == "E" and (p + 12 > first or p < begin):
                raise ValueError("Crossing earlier example")
            if source == "P" and not first <= p <= first + q.visible - 12:
                raise ValueError("Crossing supplied example")
            seq = self.train if source == "T" else self.ref.text
            actual = tuple(seq[p : p + 12])
            differences = sum(
                1 << i
                for i, (x, y) in enumerate(zip(actual, words, strict=True))
                if x != y
            )
            if 0 in actual or differences.bit_count() != 1 or not mask & differences:
                raise ValueError("Wrong example")

    def visit(self, q: Question, row: dict[str, str]) -> None:
        """Check every event number and horizon before aggregation."""
        if (q.n, q.h) != (int(row["number"]), int(row["h"])):
            raise ValueError("Queries returned out of order")
        start = self.ref.locate(q.n)
        words = self.ref.future(start)[: q.h]
        if q.h == 12:
            self.witness(q, row, words)
        clear = not any(self.screen[2 * q.row : 2 * q.row + 2])
        alpha = sum(self.alpha[w] for w in words) * 5 >= 4 * q.h
        for name, yes in zip(AREAS, (True, clear, alpha, clear and alpha), strict=True):
            if yes:
                for writer in q.writers:
                    self.counts[(writer, q.h, name)].record(
                        q, self.ref.pages[q.row], row
                    )

    def publish(self, case: Case, stage: Path) -> None:
        """Preserve all zero counts and compare with the all-start denominators."""
        for row in records(case.out / "absence.tsv"):
            for group, column in (("all", "hits"), ("clear", "clear_hits")):
                values = self.counts[(row["writer"], int(row["h"]), group)].totals
                if int(row[column]) != values["hits"]:
                    raise ValueError("Fresh counts differ")
        for table, columns in (("pieces", PARTS), ("single", CHANGES)):
            with (stage / (table + ".tsv")).open(
                "w", encoding="utf-8", newline=""
            ) as out:
                writer = csv.writer(out, delimiter="\t", lineterminator="\n")
                writer.writerow(("writer", "h", "group", *columns))
                for row in records(case.out / "absence.tsv"):
                    h = int(row["h"])
                    if table == "single" and h != 12:
                        continue
                    for area in AREAS:
                        key = (row["writer"], h, area)
                        values = self.counts[key].totals
                        writer.writerow((*key, *(values[c] for c in columns)))


def run(case: Case) -> None:
    """Require the full independent search before sharing the aggregate results."""
    with TemporaryDirectory(dir=case.out) as tmp:
        stage = Path(tmp)
        table = searches(case, stage)
        audit = Audit(case)
        for q, r in zip(questions(case), records(table), strict=True):
            audit.visit(q, r)
        audit.publish(case, stage)
        for path in stage.glob("*.tsv"):
            path.replace(case.out / path.name)


if __name__ == "__main__":
    run(parse(__doc__))
