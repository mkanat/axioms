"""Check every full paragraph answer independently of the gap-based scoring code."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.corpus.revisions.audit import priority
from ai.training.corpus.revisions.prepare import DEST
from ai.training.revisions.locations.construct import confirm, prepare, records

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.revisions.locations.construct.paths import Text
    from ai.training.revisions.locations.construct.records import Entry
    from ai.training.revisions.locations.construct.write import Action

type Results = dict[str, Counter[str]]


def best(x: Text, y: Text) -> int:
    """Check the greatest chain directly on the two-dimensional grid."""
    previous = [0] * (len(y) + 1)
    for word in x:
        row = [0]
        for j, value in enumerate(y):
            row.append(
                previous[j] + 1 if word == value else max(row[-1], previous[j + 1])
            )
        previous = row
    return previous[-1]


def render(y: Text, action: Action) -> Text:
    """Insert from the right so that the original positions never need adjustment."""
    out = list(y)
    before = len(y) + 1
    for gap, body in reversed(action):
        if gap >= before or gap < 0 or not body:
            raise ValueError("Invalid order of proposed insertions")
        out[gap:gap] = body
        before = gap
    return tuple(out)


def embedded(x: Text, y: Text) -> bool:
    """Decide the conditional copy control without constructing any full alignment."""
    remaining = iter(x)
    return all(word in remaining for word in y)


def count(stats: Results, row: Entry, candidates: dict[str, Text]) -> None:
    """Check exactness against the original later paragraph, independent of coordinates."""
    primary = candidates["primary"] == row.full
    for key, text in candidates.items():
        cell = stats[key]
        right = text == row.full
        cell["n"] += 1
        cell["exact"] += right
        cell["modified"] += text != row.y
        cell["right_length"] += len(text) == len(row.full)
        cell["gain_primary"] += right and not primary
        cell["loss_primary"] += primary and not right


def validate(row: Entry, line: str, main: Results, checks: Results) -> None:
    """Test copy conditions, span ordering and path support on every response."""
    copy = embedded(row.x, row.y)
    if copy != (row.answer.length == len(row.y)):
        raise ValueError("Wrong subsequence condition")
    choices = row.answer.choices()
    rechecked = confirm.read(line)
    bodies = {
        action: render(row.y, action)
        for action in set(choices.values()) | set(rechecked.values())
    }
    originals = {key: bodies[act] for key, act in choices.items()}
    originals.update(visible=row.y, old=row.x, subset=row.x if copy else row.y)
    supplemental = {key: bodies[act] for key, act in rechecked.items()}
    for key in ("primary", "both", "all_agree", "visible", "subset"):
        supplemental[key] = originals[key]
    if render(row.y, row.gaps) != row.full or not set(row.answer.required) <= set(
        row.answer.optional
    ):
        raise ValueError("Inconsistent reference or count sets")
    count(main, row, originals)
    count(checks, row, supplemental)


def compare(source: Path, expected: Results) -> None:
    """Compare every headline method with the independent count."""
    with source.open(encoding="ascii") as stream:
        rows = {
            r["method"]: r
            for r in csv.DictReader(stream, delimiter="\t")
            if r["sample"] == "all"
        }
    if rows.keys() != expected.keys():
        raise ValueError("Different methods")
    for key, cell in expected.items():
        for name, n in cell.items():
            if int(rows[key][name]) != n:
                raise ValueError((key, name, n, rows[key][name]))


def check(split: str, case: str) -> None:
    """Verify all responses and recompute match lengths on a distinct page sample."""
    main: Results = defaultdict(Counter)
    checks: Results = defaultdict(Counter)
    work = prepare.base(split, case)
    pages: set[int] = set()
    sample_n = n = 0
    with (work / "confirmations").open(encoding="ascii") as extra:
        for row, line in zip(records.records(split, case), extra, strict=True):
            n += 1
            pages.add(row.address.page)
            validate(row, line, main, checks)
            if priority("construct-length", row.address.page) % 64 == 0:
                sample_n += 1
                if best(row.x, row.y) != row.answer.length:
                    raise ValueError("Wrong greatest chain length")
    if split != "pilot":
        totals = dict(
            line.split()
            for line in (DEST / f"{split}.counts.tsv").read_text().splitlines()
        )
        expected = "new_rows_on_shared_pages" if case == "article" else "leads"
        if n != int(totals[expected]) or len(pages) != int(totals["leads"]):
            raise ValueError("Incomplete presentation")
    compare(work / "scores.tsv", main)
    compare(work / "confirm-scores.tsv", checks)
    with (work / "verified.tsv").open("w", encoding="ascii") as report:
        print(
            "pages",
            "rows",
            "grid_checks",
            "primary_methods",
            "return_methods",
            sep="\t",
            file=report,
        )
        print(len(pages), n, sample_n, len(main), len(checks), sep="\t", file=report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("pilot", "dev", "test"))
    parser.add_argument("case", choices=prepare.CASES)
    args = parser.parse_args()
    check(args.split, args.case)
