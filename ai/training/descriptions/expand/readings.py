"""Validate independent anonymous readings and tabulate agreement and success."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass, fields
from itertools import combinations
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.expand import inputs, panel

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

ARCHIVE = inputs.HERE / "readings.tsv"
type Votes = dict[str, tuple[str, str]]
type Decks = dict[str, dict[str, str]]


def validate(value: str) -> str:
    """Check all three independent fields and forbid a contradictory combination."""
    if (
        len(value) != 3
        or value[0] not in "01"
        or value[1] not in "01"
        or value[2] not in "SUC"
        or value.endswith("1C")
    ):
        raise ValueError("Invalid grade " + value)
    return value


def package(folder: Path) -> str:
    """Collect all readings in packet order, requiring complete and unambiguous IDs."""
    key = (folder / "assignment.tsv").read_text(encoding="utf-8")
    rows = [f"assignment\t{panel.digest(key)}"]
    for n in panel.panelists():
        hand = (folder / "packets" / f"{n}.tsv").read_text(encoding="utf-8")
        codes = [row.split("\t")[0] for row in hand.splitlines()]
        answers = (folder / "responses" / f"{n}.tsv").read_text(encoding="utf-8")
        output = []
        for item, line in zip(codes, answers.splitlines(), strict=True):
            code, grade = line.split("\t")
            if code != item:
                raise ValueError((n, "Expected", item, "got", code))
            output.append(validate(grade))
        rows.append(f"{n}\t{panel.digest(hand)}\t{''.join(output)}")
    return "\n".join(rows) + "\n"


def unpack(archive: str, data: list[panel.Candidate], decks: Decks) -> Votes:
    """Recover two grades per display only after checking the regenerated packet bytes."""
    lines = archive.splitlines()
    if lines[0] != "assignment\t" + panel.digest(panel.keyfile(data)):
        raise ValueError("Changed assignments")
    grades: dict[str, list[str]] = defaultdict(list)
    seen: set[tuple[str, int]] = set()
    for i, (n, line) in enumerate(zip(panel.panelists(), lines[1:], strict=True)):
        reader, sha, values = line.split("\t")
        deck = decks[n]
        if (
            n != reader
            or panel.digest(panel.show(deck)) != sha
            or len(values) != 3 * len(deck)
        ):
            raise ValueError(("Changed packet", n))
        for j, code in enumerate(deck):
            pair = code, i // panel.READERS
            if pair in seen:
                raise ValueError("Repeated assignment in one reader group")
            seen.add(pair)
            grades[code].append(validate(values[3 * j : 3 * j + 3]))
    if any(len(r) != panel.REPEATS for r in grades.values()) or set(grades) != {
        q.code() for q in data
    }:
        raise ValueError("Incomplete readings")
    return {code: (g[0], g[1]) for code, g in grades.items()}


class Reading(NamedTuple):
    """Keep method tags out of the reader's view until every rating is final."""

    item: panel.Candidate
    a: str
    b: str

    def passed(self) -> bool:
        """Require both independent readers to accept the whole introduction."""
        return self.a == self.b == "11S" and self.item.state != "pass"


@dataclass(slots=True)
class Counts:
    """Report each kind of agreement and both single-reader tallies."""

    n: int = 0
    complete: int = 0
    meaning: int = 0
    supported: int = 0
    unsupported_any: int = 0
    unsupported_both: int = 0
    conflict_any: int = 0
    conflict_both: int = 0
    passed: int = 0
    one: int = 0
    two: int = 0
    either: int = 0
    no_answer: int = 0
    agree_complete: int = 0
    agree_meaning: int = 0
    agree_support: int = 0
    agree_pass: int = 0
    agree_all: int = 0

    def add(self, r: Reading) -> None:
        """Count absent answers as failures, preserving them in the denominator."""
        _, a, b = r
        self.n += 1
        self.agree_complete += a[0] == b[0]
        self.agree_meaning += a[1] == b[1]
        self.agree_support += a[2] == b[2]
        self.agree_pass += (a == "11S") == (b == "11S")
        self.agree_all += a == b
        if r.item.state == "pass":
            self.no_answer += 1
            return
        self.complete += a[0] == b[0] == "1"
        self.meaning += a[1] == b[1] == "1"
        self.supported += a[2] == b[2] == "S"
        self.unsupported_any += "U" in {a[2], b[2]}
        self.unsupported_both += a[2] == b[2] == "U"
        self.conflict_any += "C" in {a[2], b[2]}
        self.conflict_both += a[2] == b[2] == "C"
        self.one += a == "11S"
        self.two += b == "11S"
        self.either += "11S" in {a, b}
        self.passed += r.passed()


def write(
    folder: Path, name: str, header: str, rows: Iterable[tuple[object, ...]]
) -> None:
    """Use one plain table per comparison."""
    with (folder / (name + ".tsv")).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(rows)


def compare(folder: Path, records: dict[str, dict[str, Reading]]) -> None:
    """Count improvement and loss on the same description and on matched title pairs."""
    methods = sorted(next(iter(records.values())))
    effects = []
    pairs = []
    for kind in ("all", "A", "C"):
        keys = [key for key in records if kind == "all" or key.startswith(kind)]
        if any(sorted(records[k]) != methods for k in keys):
            raise ValueError("Missing proposals")
        for a, b in combinations(methods, 2):
            tally = Counter(
                (records[k][a].passed(), records[k][b].passed()) for k in keys
            )
            effects.append(
                (
                    kind,
                    a,
                    b,
                    len(keys),
                    tally[(True, False)],
                    tally[(False, True)],
                    tally[(True, True)],
                    tally[(False, False)],
                )
            )
        for rule in methods:
            names = [k[:-1] for k in keys if k.endswith("a")]
            if len(names) * 2 != len(keys):
                raise ValueError("Unmatched contrast")
            left = [records[t + "a"][rule] for t in names]
            right = [records[t + "b"][rule] for t in names]
            changed = sum(
                a.item.text != b.item.text for a, b in zip(left, right, strict=True)
            )
            both = sum(
                a.passed() and b.passed() and a.item.text != b.item.text
                for a, b in zip(left, right, strict=True)
            )
            pairs.append((kind, rule, len(names), changed, both))
    write(
        folder,
        "paired",
        "subset first second n first_only second_only both neither",
        effects,
    )
    write(folder, "titles", "subset method n different both_pass", pairs)


def assess(folder: Path, data: list[panel.Candidate], ratings: Votes) -> None:
    """Keep separate reliability over unique displays and outcomes by method."""
    counts: dict[tuple[str, str], Counts] = defaultdict(Counts)
    checked = set()
    records: dict[str, dict[str, Reading]] = defaultdict(dict)
    checks = []
    for item in data:
        code = item.code()
        grade = Reading(item, *ratings[code])
        if item.rule.startswith("check_"):
            checks.append(
                (item.request.key, item.rule.removeprefix("check_"), grade.a, grade.b)
            )
            continue
        page = item.request.key
        if code not in checked:
            counts[("all", "unique")].add(grade)
            checked.add(code)
        for kind in ("all", page[0]):
            counts[(kind, item.rule)].add(grade)
        records[page][item.rule] = grade
    if len(records) != panel.PROMPTS:
        raise ValueError("Unmatched displays")
    labels = [f.name for f in fields(Counts)]
    write(
        folder,
        "quality",
        "subset method " + " ".join(labels),
        ((*k, *(getattr(v, f) for f in labels)) for k, v in sorted(counts.items())),
    )
    write(folder, "checks", "control expected one two", checks)
    compare(folder, records)


def main() -> None:
    """Verify every anonymous card and assignment before decoding a comparison."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("collect", "score"))
    parser.add_argument("source")
    parser.add_argument("method", choices=("both", "return"))
    args = parser.parse_args()
    data = [*panel.proposals(args.source, args.method), *panel.controls()]
    archive = (
        package(panel.FOLDER)
        if args.step == "collect"
        else ARCHIVE.read_text(encoding="utf-8")
    )
    ratings = unpack(archive, data, panel.distribute(data))
    if args.step == "collect":
        with ARCHIVE.open("x", encoding="utf-8") as stream:
            stream.write(archive)
    assess(panel.FOLDER, data, ratings)


if __name__ == "__main__":
    main()
