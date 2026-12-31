"""Independently scan unindexed training words for a deterministic sample of saved answers."""

from __future__ import annotations

import argparse
import csv
import struct
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.simple.mobility.transfer.records import AWAY, DETAIL, ROW, words
from ai.training.simple.mobility.transfer.run import EDITIONS, HOME, METHODS, OUT, PARTS

if TYPE_CHECKING:
    from pathlib import Path

type Phrase = tuple[str, ...]
type Site = tuple[int, int, Phrase]
type Description = dict[str, int]


def select(n: int, k: int) -> list[int]:
    """Spread sample points over a whole ordered sequence without examining scores."""
    total = min(n, k)
    return [(i * n + n // 2) // total for i in range(total)]


def at(line: Phrase, pos: int, width: int, offset: int) -> Phrase:
    """Read a training phrase measured outward from a visible word at pos."""
    start = pos - offset - width + 1 if offset > 0 else pos - offset
    return line[start : start + width] if start >= 0 else ()


def vote(samples: list[Site]) -> tuple[int, int, int]:
    """Read at most six columns, keeping only the majority or earliest tied answer."""
    points = sorted(samples)
    best = 0
    pages = 0
    if not points:
        return 0, 0, 0
    for i in range(6):
        count = Counter(p[2][i] for p in points)
        word, n = count.most_common(1)[0]
        points = [p for p in points if p[2][i] == word]
        if i == 0:
            best = n
            pages = len({p[1] for p in points})
        if word == "":
            break
    return points[0][0], best, pages


@dataclass
class Test:
    """One accepted exchange to replay by raw substring comparisons."""

    stem: Phrase
    reform: Phrase
    y: Phrase
    link: int
    left: str
    record: Description
    literal: list[Site] = field(default_factory=list)
    transferred: list[Site] = field(default_factory=list)
    excluded: set[int] = field(default_factory=set)
    supporters: set[int] = field(default_factory=set)

    def count(
        self, row: Phrase, pos: int, page: int, location: int, companion: Phrase
    ) -> None:
        """Reconstruct every literal and exchanged continuation from the raw texts."""
        end = pos + 1
        if end >= len(self.stem) and row[end - len(self.stem) : end] == self.stem:
            if (
                self.left
                and end > len(self.stem)
                and row[pos - len(self.stem)] == self.left
            ):
                raise ValueError("An earlier literal position is available")
            self.literal.append((location, page, (*row[end : end + 6], "")))
        if (
            location & AWAY
            and end >= len(self.reform)
            and row[end - len(self.reform) : end] == self.reform
        ):
            self.transferred.append((location, page, (*row[end : end + 6], "")))
            if any(
                companion[j : j + len(self.y)] == self.y for j in range(len(companion))
            ):
                self.supporters.add(page)

    def compare(self) -> None:
        """Check counts, winning donors, six-column order, and page exclusions."""
        literal, count, _ = vote(self.literal)
        transfer, support, pages = vote(self.transferred)
        observed = {
            "literal": literal,
            "base_support": count,
            "base_count": len(self.literal),
            "third": transfer,
            "support": support,
            "n": len(self.transferred),
        }
        if pages < 2 or support * 2 <= len(self.transferred):
            raise ValueError("Transfer lacks a majority from multiple pages")
        for skip, key, field_name in (
            (self.excluded, "outside", "other_pages"),
            (self.excluded | self.supporters, "unpaired", "independent"),
        ):
            samples = [p for p in self.transferred if p[1] not in skip]
            observed[field_name] = len(samples)
            site, n, distinct = vote(samples)
            observed[key] = site if n * 2 > len(samples) and distinct >= 2 else literal
        for key, value in observed.items():
            if self.record[key] != value:
                raise ValueError(f"Disagreement on {key} for {self.stem}")


def recover(
    row: Phrase, cut: int, edge: tuple[Phrase, ...], side: str, record: Description
) -> Test:
    """Reconstruct the exchanged opening and its measured literal length."""
    x, y = edge if side == "simple" else edge[::-1]
    stop = cut - record["right"]
    start = stop - len(y)
    if row[start:stop] != y:
        raise ValueError("Wrong terminal phrase")
    left = start + record["right"] - record["kept"]
    reform = (*row[left:start], *x, *row[stop:cut])
    prior = cut - record["width"]
    return Test(
        row[prior:cut],
        reform,
        y,
        record["link"],
        row[prior - 1] if prior else "",
        record,
    )


def prompts(root: Path, dest: Path, part: str, side: str, k: int) -> list[Test]:
    """Recover the exposed positions before reading the raw training data."""
    with (dest / "actions.tsv").open(encoding="utf-8") as f:
        active = [
            (int(r["page"]), int(r["cut"])) for r in csv.DictReader(f, delimiter="\t")
        ]
    wanted = {active[i] for i in select(len(active), k)}
    with (HOME / "mobility" / "exchanges.tsv").open(encoding="utf-8") as source:
        dictionary: list[tuple[Phrase, ...]] = [
            tuple(tuple(s.split()) for s in line.split("\t")[:2]) for line in source
        ]
    out: list[Test] = []
    by_link: dict[tuple[Phrase, ...], list[Test]] = defaultdict(list)
    offset = 0
    with (
        (root / f"{part}.{side}.txt").open(encoding="utf-8") as lines,
        (dest / "answers").open("rb") as answers,
    ):
        for i, line in enumerate(lines):
            row = tuple(line.casefold().split())
            for cut in range(1, len(row) + 1):
                if (i, cut) not in wanted:
                    continue
                answers.seek(ROW.size * (offset + cut - 1))
                record = dict(
                    zip(
                        (*METHODS, *DETAIL),
                        (int(w) for w in ROW.unpack(answers.read(ROW.size))),
                        strict=True,
                    )
                )
                edge = dictionary[record["link"]]
                example = recover(row, cut, edge, side, record)
                by_link[edge].append(example)
                out.append(example)
            offset += len(row)
    if len(out) != len(wanted):
        raise ValueError("Missing saved decisions")
    with (HOME / "mobility" / "witnesses.tsv").open(encoding="utf-8") as source:
        for line in source:
            x_words, y_words, number, *_ = line.split("\t")
            key = (tuple(x_words.split()), tuple(y_words.split()))
            for item in by_link.get(key, []):
                item.excluded.add(int(number))
    return out


@dataclass
class Probe:
    """Check a possible assignment, including those that were never written."""

    y: Phrase
    z: str
    offset: int
    partner: dict[Phrase, int]
    expected: int
    given: int = 0

    def inspect(self, row: Phrase, pos: int, *, other: bool) -> None:
        """Look at fixed signed positions directly, without sorting or indexing them."""
        for d in (-3, -2, -1, 1, 2, 3):
            if at(row, pos, len(self.y), d) == self.y:
                if d == self.offset:
                    raise ValueError("Known placement was retained")
                self.given |= 1 << 10
        if not other:
            return
        for width in (1, 2, 3):
            level = self.partner.get(at(row, pos, width, self.offset))
            if level:
                self.given |= sum(1 << i for i in range(level - 1, 3))
            if at(row, pos, width, -self.offset) in self.partner:
                self.given |= 1 << 3
            farther = self.offset + (1 if self.offset > 0 else -1)
            if at(row, pos, width, farther) in self.partner:
                self.given |= 1 << 4

    def compare(self) -> None:
        """Check all three cumulative placement flags and the primary controls."""
        if self.given != self.expected & ((1 << 10) | 31):
            raise ValueError(
                f"Different placements for {self.y} and {self.z} at {self.offset}"
            )


def probes(dest: Path, side: str, k: int) -> list[Probe]:
    """Sample ordered assignment pairs after decisions have been recorded."""
    table: dict[Phrase, dict[Phrase, int]] = defaultdict(dict)
    with (HOME / "mobility" / "exchanges.tsv").open(encoding="utf-8") as source:
        for line in source:
            a, b, level, _ = line.rstrip().split("\t")
            x, y = (a, b) if side == "simple" else (b, a)
            table[tuple(y.split())][tuple(x.split())] = int(level)
    labels = words(OUT)
    result: list[Probe] = []
    with (dest / "questions").open("rb") as q, (dest / "choices").open("rb") as a:
        for index in select((dest / "questions").stat().st_size // 36, k):
            q.seek(index * 36)
            a.seek(index * 24)
            candidates = tuple(int(w) for w in struct.unpack("<9I", q.read(36)))
            answers = tuple(int(w) for w in struct.unpack("<6I", a.read(24)))
            d = candidates[-1]
            offset = d + 1 if d < 4 else 3 - d
            for i in (0, 1):
                y = tuple(labels[n] for n in candidates[3 * i : 3 * i + 3] if n)
                for j in (0, 1):
                    result.append(
                        Probe(
                            y,
                            labels[candidates[6 + j]],
                            offset,
                            table[y],
                            answers[2 * i + j],
                        )
                    )
    return result


def audit(root: Path, dest: Path, part: str, side: str, n: int) -> None:
    """Read each training file once, as ordinary words from the beginning."""
    exchanges = prompts(root, dest, part, side, n)
    signed = probes(dest, side, n)
    endings: dict[str, list[Test]] = defaultdict(list)
    requests: dict[str, list[Probe]] = defaultdict(list)
    for test in exchanges:
        for last in {test.stem[-1], test.reform[-1]}:
            endings[last].append(test)
    for check in signed:
        requests[check.z].append(check)
    other = "en" if side == "simple" else "simple"
    starts = [1, 1 | AWAY]
    with (
        (HOME / f"train.{side}.txt").open(encoding="utf-8") as a,
        (HOME / f"train.{other}.txt").open(encoding="utf-8") as b,
    ):
        for page, pair in enumerate(zip(a, b, strict=True)):
            rows = tuple(tuple(s.casefold().split()) for s in pair)
            for j, row in enumerate(rows):
                for pos, z in enumerate(row):
                    for item in endings.get(z, []):
                        item.count(row, pos, page, starts[j] + pos, rows[0])
                    for probe in requests.get(z, []):
                        probe.inspect(row, pos, other=bool(j))
                starts[j] += len(row) + 1
    for example in exchanges:
        example.compare()
    for candidate in signed:
        candidate.compare()
    print(
        dest,
        len(exchanges),
        "openings and",
        len(signed),
        "candidate placements independently verified",
    )


def main() -> None:
    """Audit a specified edition with a fixed sample size."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=PARTS)
    parser.add_argument("side", choices=EDITIONS)
    parser.add_argument("--different", action="store_true")
    parser.add_argument("--sample", type=int, default=12)
    args = parser.parse_args()
    root = HOME / "different" if args.different else HOME
    folder = OUT / "different" if args.different else OUT
    audit(root, folder / f"{args.part}.{args.side}", args.part, args.side, args.sample)


if __name__ == "__main__":
    main()
