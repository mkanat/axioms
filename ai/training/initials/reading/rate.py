"""Validate the blind assessments and compare the six proposals on the same openings."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.initials.reading.packet import (
    FOLDER,
    METHODS,
    RIDES,
    N,
    cases,
    distinct,
    packets,
    render,
)
from ai.training.initials.reading.verify import parse

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.initials.reading.packet import Case, Display
    from ai.training.initials.reading.verify import Mark


class Votes(NamedTuple):
    """Retain independent votes on the same proposed text."""

    a: Mark
    b: Mark

    def accepted(self) -> bool:
        """Require both readers to find a natural and plausible continuation."""
        return self.a.grade == self.b.grade == "A"

    def start(self) -> int:
        """Return a visible start only if both readers agree on the positive index."""
        return self.a.begin if self.a.begin == self.b.begin else 0

    def named(self) -> bool:
        """Require both a plausible continuation and a shared boundary."""
        return self.accepted() and self.start() > 0


type Judgments = dict[Display, Votes]


def collect(items: set[Display], split: str) -> str:
    """Recreate each packet exactly before accepting any ratings."""
    work = FOLDER / split
    lines = []
    for code, tasks in packets(items, split):
        text = (work / (code + ".tsv")).read_text(encoding="utf-8")
        if text != render(tasks):
            raise ValueError(f"Packet {code} has changed")
        raw = (work / (code + ".ratings")).read_text(encoding="utf-8")
        grades = parse(text, raw)
        for i, (d, g) in enumerate(zip(tasks, grades, strict=True), 1):
            lines.append(f"{code}\t{i:03}\t{d.digest()}\t{g.grade}\t{g.begin}\n")
    return "".join(lines)


def read(items: set[Display], split: str, ledger: str) -> Judgments:
    """Validate stored display identities, positions and packet order."""
    grades: dict[str, dict[Display, Mark]] = {r: {} for r in RIDES}
    stream = iter(ledger.splitlines())
    for code, tasks in packets(items, split):
        lines = []
        for i, d in enumerate(tasks, 1):
            line = next(stream, "")
            ticket, j, identifier, grade, begin = line.split("\t")
            if (ticket, j, identifier) != (code, f"{i:03}", d.digest()):
                raise ValueError("Altered assignment")
            lines.append(f"{j}\t{grade}\t{begin}\n")
        values = parse(render(tasks), "".join(lines))
        grades[code[0]].update(zip(tasks, values, strict=True))
    if next(stream, None) is not None:
        raise ValueError("Surplus ratings")
    return {d: Votes(grades["a"][d], grades["b"][d]) for d in items}


def groups(rows: list[Case]) -> Iterator[tuple[str, list[Case]]]:
    """Separate the uses of short forms from unrelated author continuations."""
    yield "all", rows
    yield "clear", [r for r in rows if r.clear]
    first = {}
    for r in rows:
        first.setdefault(r.choices["prefer"].left, r)
    yield "distinct hints", list(first.values())
    yield "uncut", [r for r in rows if r.column <= 12]
    yield "short", [r for r in rows if r.choices["author"].short()]
    yield "other", [r for r in rows if not r.choices["author"].short()]
    yield (
        "all missed",
        [
            r
            for r in rows
            if all(r.choices[m] != r.choices["author"] for m in METHODS[:-1])
        ],
    )
    yield "prefer hit", [r for r in rows if r.choices["prefer"] == r.choices["author"]]
    yield (
        "prefer missed",
        [r for r in rows if r.choices["prefer"] != r.choices["author"]],
    )


def agreement(judgments: Judgments) -> None:
    """Give agreements for all displays, including the two plausibility decisions."""
    votes = list(judgments.values())
    shorts = [v for d, v in judgments.items() if d.short()]
    print(
        "displays",
        len(votes),
        "same grade",
        sum(v.a.grade == v.b.grade for v in votes),
        "both A or neither",
        sum((v.a.grade == "A") == (v.b.grade == "A") for v in votes),
    )
    print(sorted(Counter(v.a.grade + v.b.grade for v in votes).items()))
    print(
        "shorts",
        len(shorts),
        "same start including zero",
        sum(v.a.begin == v.b.begin for v in shorts),
        "same positive",
        sum(v.start() > 0 for v in shorts),
        "both positive",
        sum(min(v.a.begin, v.b.begin) > 0 for v in shorts),
        "either positive",
        sum(max(v.a.begin, v.b.begin) > 0 for v in shorts),
    )


def report(rows: list[Case], judgments: Judgments) -> None:
    """Show outcomes per method, with paired changes against Prefer."""
    agreement(judgments)
    for group, data in groups(rows):
        print("group", group, len(data))
        print(
            "method exact short accept a b unusable start named changed win loss named_win named_loss"
        )
        for m in METHODS:
            pairs = [(r.choices["prefer"], r.choices[m]) for r in data]
            rv = [(judgments[p], judgments[q]) for p, q in pairs]
            print(
                m,
                sum(r.choices[m] == r.choices["author"] for r in data),
                sum(q.short() for p, q in pairs),
                sum(v.accepted() for _, v in rv),
                sum(v.a.grade == "A" for _, v in rv),
                sum(v.b.grade == "A" for _, v in rv),
                sum("X" in {v.a.grade, v.b.grade} for _, v in rv),
                sum(v.start() > 0 for _, v in rv),
                sum(v.named() for _, v in rv),
                sum(p != q for p, q in pairs),
                sum(u.accepted() and not v.accepted() for u, v in rv),
                sum(v.accepted() and not u.accepted() for u, v in rv),
                sum(u.named() and not v.named() for u, v in rv),
                sum(v.named() and not u.named() for u, v in rv),
            )
        tied = [(r.begin, judgments[r.choices["prefer"]]) for r in data]
        print(
            "agreed on inferred start",
            sum(v.start() == begin for begin, v in tied),
            "plus accepted",
            sum(v.start() == begin and v.accepted() for begin, v in tied),
        )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=N, default="dev")
    cli.add_argument("--gather", action="store_true")
    args = cli.parse_args()
    sample = cases(args.split)
    displays = distinct(sample)
    saved = Path(__file__).with_name(args.split + ".tsv")
    if args.gather:
        output = collect(displays, args.split)
        read(displays, args.split, output)
        if saved.exists() and saved.read_text(encoding="utf-8") != output:
            raise ValueError("Would replace existing grades")
        saved.write_text(output, encoding="utf-8")
    report(sample, read(displays, args.split, saved.read_text(encoding="utf-8")))
