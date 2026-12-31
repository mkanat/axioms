"""Count new proposals alongside their exact recoveries and source witnesses."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.descriptions.checks.inventory import Found, records, suffixes
from ai.training.descriptions.checks.ledger import read, read_pages, rule
from ai.training.descriptions.checks.panels import roster
from ai.training.descriptions.checks.requests import location, verify
from ai.training.descriptions.checks.score import publish

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.descriptions.checks.exposure import Words
    from ai.training.descriptions.checks.ledger import Answer
    from ai.training.descriptions.checks.panels import Roster
    from ai.training.descriptions.checks.score import Row


@dataclass(slots=True)
class Outputs:
    """Use the same exposure test on the issued answer and the hidden row."""

    n: int = 0
    eligible: int = 0
    delivered: int = 0
    unseen_label: int = 0
    unseen_hit: int = 0
    outside_labels: int = 0
    outside_prose: int = 0
    prompt: int = 0
    new: Counter[Words] = field(default_factory=Counter)
    correct: Counter[Words] = field(default_factory=Counter)

    def add(self, expected: Words, truth: Found, a: Answer, w: Found) -> None:
        """Omit empty and unfinished replies from the stock of invented descriptions."""
        self.n += 1
        self.eligible += bool(expected) and truth.fresh()
        if a.state != "end" or not a.words:
            return
        self.delivered += 1
        self.unseen_label += not w.train_description
        self.outside_labels += not w.inside_description
        self.outside_prose += not w.prose
        self.prompt += w.local
        self.unseen_hit += not w.train_description and a.words == expected
        if w.fresh():
            self.new[a.words] += 1
            if a.words == expected:
                self.correct[a.words] += 1

    def result(self) -> dict[str, int]:
        """Compare emitted strings with distinct written forms."""
        return {
            "n": self.n,
            "finished_nonempty": self.delivered,
            "unseen_label": self.unseen_label,
            "unseen_label_hits": self.unseen_hit,
            "outside_labels": self.outside_labels,
            "outside_prose": self.outside_prose,
            "in_prompt": self.prompt,
            "eligible_new": self.eligible,
            "proposed_new": self.new.total(),
            "exact_new": self.correct.total(),
            "distinct_new": len(self.new),
            "distinct_exact": len(self.correct),
        }


def inspect(
    path: Path, rows: Sequence[Roster], writer: Path, *, partial: bool = False
) -> Iterator[tuple[Found, Found]]:
    """Verify all question and exposure coordinates before checking success."""
    verify(path.with_suffix(".sha256"), path, writer)
    with path.open(encoding="utf-8") as f:
        data = csv.reader(f, delimiter="\t")
        if next(data) != [
            "ordinal",
            "cut",
            *Found._fields,
            *("truth_" + k for k in Found._fields),
            *("remainder_" + k for k in Found._fields if partial),
        ]:
            raise ValueError("Unexpected exposure columns")
        roster_keys = ((r, k) for r in rows for k in r.page.cuts(partial=partial))
        for (r, expected), values in zip(roster_keys, data, strict=True):
            i, k, *values_ = map(int, values)
            if (i, k) != (r.page.ordinal, expected) or Found(
                *values_[4:8]
            ) != r.record.whole:
                raise ValueError("Exposure record mismatch")
            if len(values_) != (12 if partial else 8):
                raise ValueError("Invalid exposure record")
            w = Found(*values_[:4])
            yield w, Found(*values_[8:]) if partial else w


def summarize(rows: Sequence[Roster], path: Path, catalog: Path) -> dict[str, Outputs]:
    """Count each materialized proposal, including novel mistakes."""
    groups = defaultdict(Outputs)
    stream = read(path, [r.page for r in rows])
    for r, a, (w, _) in zip(rows, stream, inspect(catalog, rows, path), strict=True):
        if r.page.paired():
            if a.matches(r.page.label) and w != r.record.whole:
                raise ValueError(("Position mismatch", path, r.page.ordinal))
            for key in ("paired", r.page.shared):
                groups[key].add(r.page.label, r.record.whole, a, w)
            if r.record.whole.fresh():
                groups["new_target"].add(r.page.label, r.record.whole, a, w)
            if r.page.status == "present" and r.page.shared == "clear":
                groups["untouched_clear"].add(r.page.label, r.record.whole, a, w)
    return groups


def continuations(
    rows: Sequence[Roster], path: Path, catalog: Path, tails: Path
) -> dict[str, Outputs]:
    """Separate a novel completion from an unseen combination with an old tail."""
    groups = defaultdict(Outputs)
    pages = [r.page for r in rows]
    stream = read(path, pages, partial=True)
    cases = ((r, k) for r in rows for k in r.page.cuts(partial=True))
    for (r, k), a, (w, v), truth in zip(
        cases,
        stream,
        inspect(catalog, rows, path, partial=True),
        suffixes(tails, pages),
        strict=True,
    ):
        if not r.page.paired():
            continue
        label = r.page.label
        expected = label[k:]
        if a.matches(expected) and (w != r.record.whole or v != truth):
            raise ValueError(("Remainder mismatch", path, r.page.ordinal, k))
        group = "continuing" if expected else "terminal"
        whole = a._replace(words=label[:k] + a.words)
        groups["paired"].add(label, r.record.whole, whole, w)
        groups[group + "_whole"].add(label, r.record.whole, whole, w)
        groups[group + "_tail"].add(expected, truth, a, v)
        if len(expected) >= 2:
            groups["two_up_tail"].add(expected, truth, a, v)
            if r.record.whole.fresh():
                groups["two_up_new_whole_tail"].add(expected, truth, a, v)
            if r.page.shared == "clear":
                groups["two_up_clear_tail"].add(expected, truth, a, v)
    return groups


def run(
    split: str, paths: Sequence[Path], *, pilot: bool, partial: bool = False
) -> None:
    """Require independent switches for proposal and target matching."""
    base = location(split, pilot=pilot)
    pages = list(read_pages(split, pilot=pilot))
    rows = roster(pages, records(base / f"{split}.truth.tsv", pages))
    out: list[Row] = []
    variant = ".prefix" if partial else ""
    for path in paths:
        name = rule(path, split, partial=partial)
        catalog = base / f"{split}.{name}{variant}.exposure.tsv"
        groups = (
            continuations(rows, path, catalog, base / f"{split}.truth.prefix.tsv")
            if partial
            else summarize(rows, path, catalog)
        )
        for label, v in sorted(groups.items()):
            out.append({"writer": name, "group": label, **v.result()})
        a = groups["paired"]
        print(name, a.new.total(), "new,", a.correct.total(), "exact")
    publish(base / f"{split}{variant}.novel.tsv", out)


if __name__ == "__main__":
    command = argparse.ArgumentParser(description=__doc__)
    command.add_argument("split", choices=("dev", "test"))
    command.add_argument("files", nargs="+", type=Path)
    command.add_argument("--pilot", action="store_true")
    command.add_argument("--prefix", action="store_true")
    args = command.parse_args()
    run(args.split, args.files, pilot=args.pilot, partial=args.prefix)
