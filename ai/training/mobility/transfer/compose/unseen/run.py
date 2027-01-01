"""Regenerate the full-text blind packs and score the two separate panels."""

from __future__ import annotations

import argparse
import random
from collections import Counter
from itertools import batched, combinations
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.mobility.pg19 import PG
from ai.training.mobility.transfer.compose.books.generate import mapping
from ai.training.mobility.transfer.compose.books.run import coverage, outcome, planning
from ai.training.mobility.transfer.compose.run import JOINT, SINGLES, Case
from ai.training.mobility.transfer.compose.unseen.coverage import HERE, brown

if TYPE_CHECKING:
    from collections.abc import Iterator

WORK = Path("tmp/mobility-compose/unseen")


def selected() -> list[Case]:
    """Restore each book, paragraph and edit using its designated training map."""
    sample = []
    for name, fixed in (("brown", brown()), ("books", mapping())):
        for line in (HERE / f"{name}.tsv").read_text(encoding="utf-8").splitlines():
            doc, index, a, b, c, apart = line.split()
            number = int(index)
            with (PG / "parts" / doc).open(encoding="utf-8") as source:
                words = next(s for no, s in enumerate(source) if no == number).split()
            edits = int(a), int(b), int(c)
            changed = words.copy()
            for i in edits:
                changed[i] = fixed[words[i]]
            if apart != "7" or any(
                len({row[i] for i in edits}) < 3 for row in (words, changed)
            ):
                raise ValueError("Invalid edits")
            sample.append(
                Case(name, number, doc, edits, words, changed, (True,) * 3, (True,) * 3)
            )
    if len({(c.split, c.doc) for c in sample}) != len(sample):
        raise ValueError("Duplicate book within a study")
    if len({c.sentence(m) for c in sample for m in range(8)}) != len(sample) * 8:
        raise ValueError("Duplicate text")
    return sample


def packs(sample: list[Case]) -> Iterator[tuple[str, list[tuple[Case, int]]]]:
    """Hide map, title, mask and edit count. Each reader gets one version per case."""
    rng = random.Random(20270106)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - Repeatable blinding.
    order = sample.copy()
    rng.shuffle(order)
    for digit, batch in enumerate(batched(order, 151), 1):
        ballots: list[list[tuple[Case, int]]] = [[] for _ in range(7)]
        for c in batch:
            for ballot, m in zip(ballots, rng.sample(range(1, 8), 7), strict=True):
                ballot.append((c, m))
        for name, b in zip("abcdefg", ballots, strict=True):
            rng.shuffle(b)
            yield f"{digit}{name}", b


def prepare(sample: list[Case]) -> None:
    """Write text to local scratch only."""
    WORK.mkdir(parents=True, exist_ok=True)
    ids = {}
    for name, pack in packs(sample):
        for i, (c, m) in enumerate(pack, 1):
            ids[(c.split, c.doc, m)] = f"{name}{i:03}"
        lines = [f"{i:03} {c.sentence(m)}\n" for i, (c, m) in enumerate(pack, 1)]
        (WORK / f"{name}.txt").write_text("".join(lines), encoding="utf-8")

    with (WORK / "manifest.tsv").open("w", encoding="utf-8") as out:
        for c in sample:
            print(
                c.split,
                c.doc,
                c.number,
                *(ids[(c.split, c.doc, m)] for m in (*SINGLES, *JOINT)),
                sep="\t",
                file=out,
            )


type Key = tuple[str, str]
type Scores = dict[Key, dict[int, str]]
type Agreement = dict[Key, set[int]]


def decisions(sample: list[Case]) -> tuple[Scores, Agreement]:
    """Key by study and book, requiring a review for each initial split or uncertainty."""
    keys = {
        f"{name}{i:03}": ((c.split, c.doc), m)
        for name, pack in packs(sample)
        for i, (c, m) in enumerate(pack, 1)
    }
    scores: Scores = {(c.split, c.doc): {} for c in sample}
    agreed: Agreement = {item: set() for item in scores}
    votes = Counter()
    for line in (HERE / "votes.tsv").read_text(encoding="utf-8").splitlines():
        key, x, y, *extra = line.split("\t")
        item, m = keys.pop(key)
        votes[(item[0], x + y)] += 1
        if x == y != "U":
            if extra:
                raise ValueError("Unneeded review")
            score = x
            agreed[item].add(m)
        else:
            score, _ = extra
        if not {x, y, score} <= {"P", "F", "U"}:
            raise ValueError("Bad vote")
        scores[item][m] = score
    if keys:
        raise ValueError("Missing votes")
    print("Paired votes", votes)
    return scores, agreed


def bounds(rows: list[dict[int, str]]) -> tuple[tuple[int, int], tuple[int, int]]:
    """Allow unknown votes to affect both eligibility and combination failure."""
    low_n = low_d = high_n = high_d = 0
    for status in rows:
        singles = {status[m] for m in SINGLES}
        if "F" in singles:
            continue
        combined = {status[m] for m in JOINT}
        required = "U" not in singles
        certain = "F" in combined
        possible = combined != {"P"}
        # Include an optional case only when it favors the endpoint in question.
        low_d += required or not certain
        low_n += required and certain
        high_d += required or possible
        high_n += possible
    return (low_n, low_d), (high_n, high_d)


def report(panel: list[Case], scores: Scores, agreed: Agreement) -> None:
    """Count all attempts and the consequences of checking each single first."""
    total = Counter()
    conditional = Counter()
    predictions = Counter()
    triples = Counter()
    for c in panel:
        key = c.split, c.doc
        status = scores[key]
        for m, label in status.items():
            total[(m.bit_count(), label)] += 1
        for m in JOINT:
            allow = all(status[k] == "P" for k in SINGLES if k & m)
            predictions[(allow, status[m])] += 1
        if 7 in agreed[key]:
            triples[("both readers", status[7])] += 1
        for name, group in (
            ("singles", SINGLES),
            ("doubles", JOINT[:-1]),
            ("all six", range(1, 7)),
        ):
            if all(status[m] == "P" for m in group):
                triples[(name, status[7])] += 1
        if any(status[k] == "F" for k in SINGLES):
            triples[("failed single", status[7])] += 1
        result = outcome(status)
        if result != "outside":
            conditional[("all", result)] += 1
            for m in JOINT[:-1]:
                conditional[("doubles", status[m])] += 1
            if len(agreed[key]) == 7:
                conditional[("unanimous", result)] += 1
            if all(k in agreed[key] for k in SINGLES):
                rejected = any(m in agreed[key] and status[m] == "F" for m in JOINT)
                conditional[
                    ("singles agree", "both reject" if rejected else "other")
                ] += 1
        if c.split == "books" or result in {"failure", "uncertain"}:
            print(
                c.doc,
                c.number,
                "".join(status[m] for m in (*SINGLES, *JOINT)),
                sorted(agreed[key]),
            )
    print("Exact originals", len(panel), "alternatives", total)
    print("Predicted / observed", predictions)
    print("Triple outcomes by subgroup", triples)
    print("All singles passing", conditional)
    keys = [(c.split, c.doc) for c in panel]
    print(
        "Conditional bounds varying uncertainties",
        bounds([scores[key] for key in keys]),
    )
    print(
        "Conditional bounds varying all reviews",
        bounds(
            [
                {
                    m: grade if m in agreed[key] else "U"
                    for m, grade in scores[key].items()
                }
                for key in keys
            ]
        ),
    )


def main() -> None:
    """Freeze the reader inputs or replay the saved decisions."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare", action="store_true")
    args = parser.parse_args()
    sample = selected()
    planning(600)
    planning(320)
    results = None if args.prepare else decisions(sample)
    if args.prepare:
        prepare(sample)
    for name in ("brown", "books"):
        panel = [c for c in sample if c.split == name]
        print(name, len(panel))
        coverage(panel)
        print(
            "Distinct unordered target pairs",
            len(
                {
                    tuple(sorted((c.changed[i], c.changed[j])))
                    for c in panel
                    for i, j in combinations(c.edits, 2)
                }
            ),
        )
        print("Spans", Counter(c.edits[2] - c.edits[0] for c in panel))
        if results is not None:
            report(panel, *results)


if __name__ == "__main__":
    main()
