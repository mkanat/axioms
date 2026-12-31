"""Join the independently written reference answers to frozen predictions."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from statistics import mean
from typing import TYPE_CHECKING

from ai.training.relations.checks import ordinal
from ai.training.relations.run import (
    FIELDS,
    STUDIES,
    demos,
    domains,
    output,
    panel_pages,
    records,
    source,
    titles,
)
from ai.training.relations.transfer import WIDTH, occurrences

if TYPE_CHECKING:
    from collections.abc import Iterator

type Key = tuple[str, str, str]
type Choices = dict[str, list[str]]
type Predictions = dict[Key, tuple[Choices, list[tuple[int, list[str]]]]]


def credit(label: str, answers: list[str]) -> Fraction:
    """Split one point evenly across tied winners. No evidence earns zero."""
    return Fraction(1, len(answers)) if label in answers else Fraction()


def frozen(study: str) -> Predictions:
    """Check that every question has one entry, including abstentions."""
    results: Predictions = {}
    with output(study).open(encoding="utf-8") as rows:
        for line in rows:
            domain, field, title, choices, subsets = json.loads(line)
            key = (domain, field, title)
            if key in results:
                raise ValueError(f"Duplicate prediction for {key}")
            results[key] = choices, subsets
    expected = {(d, f, t) for d in domains(study) for f in FIELDS for t in titles(d)}
    if results.keys() != expected:
        raise ValueError("Predictions do not cover the questions exactly")
    return results


def panels(study: str) -> Iterator[tuple[str, list[dict[str, str]]]]:
    """Check the reference files and preserve each 30-subject group."""
    for domain in domains(study):
        references = list(records(f"{domain}.answers"))
        if [r["title"] for r in references] != titles(domain):
            raise ValueError(f"Unexpected reference subjects in {domain}")
        exposed = {y for f in FIELDS for _, y in demos(domain, f)}
        for r in references:
            if r["first"] == r["second"]:
                raise ValueError(f"Ambiguous pair for {r['title']}")
            for field in FIELDS:
                label = r[field]
                if label in exposed or not 1 <= len(label.split()) <= WIDTH:
                    raise ValueError(f"Unexpected reference for {r['title']}")
                if set(label.casefold().split()).intersection(
                    r["title"].casefold().split()
                ):
                    raise ValueError(f"Title shares part of reference for {r['title']}")
        for start in range(0, len(references), 30):
            yield domain, references[start : start + 30]


def partial(
    sizes: dict[int, Fraction], label: str, subsets: list[tuple[int, list[str]]]
) -> None:
    """Average over every choice of demonstrations of the specified size."""
    groups: dict[int, list[Fraction]] = defaultdict(list)
    for n, winners in subsets:
        groups[n].append(credit(label, winners))
    for n, values in groups.items():
        sizes[n] += mean(values)


@dataclass
class Counts:
    """Summarize trials and strict successes on both questions about a title."""

    answered: int = 0
    tied: int = 0
    unique: int = 0
    points: Fraction = Fraction()
    other: Fraction = Fraction()
    changed: int = 0
    both: int = 0

    def add(self, winners: list[str], label: str, other: str) -> None:
        """Score the same prediction against each of the two possible tasks."""
        self.answered += bool(winners)
        self.tied += len(winners) > 1
        self.unique += winners == [label]
        self.points += credit(label, winners)
        self.other += credit(other, winners)

    def pair(self, a: list[str], b: list[str], x: str, y: str) -> None:
        """Require a unique answer on both sides for a change to count."""
        self.changed += len(a) == len(b) == 1 and a != b
        self.both += a == [x] and b == [y]


def audit(study: str) -> None:
    """Look for literal prompt copies and try an easier position from Start."""
    pages = panel_pages(study)
    with (source(study) / "train.txt").open(encoding="utf-8") as rows:
        body = "\n".join(" " + row.rstrip() + " " for row in rows if "=" in row)
    hits = Counts()
    literal = reverse = 0
    for domain, group in panels(study):
        keys = [r["title"] for r in group]
        a, b = (ordinal(pages, demos(domain, f), keys) for f in FIELDS)
        for r in group:
            title, x, y = r["title"], r["first"], r["second"]
            hits.add(a[title], x, y)
            hits.add(b[title], y, x)
            hits.pair(a[title], b[title], x, y)
            for answer in (x, y):
                literal += f" {title} = {answer} " in body
                reverse += f" {answer} = {title} " in body
    print("literal questions witnessed in forward, reverse order", literal, reverse)
    print("ordinal", hits, "credit", float(hits.points))


def report(study: str, *, details: bool = False) -> None:
    """Compare each method over the same subjects without conditioning on support."""
    predictions = frozen(study)
    pages = panel_pages(study)
    totals: dict[str, Counts] = defaultdict(Counts)
    sizes: dict[int, Fraction] = defaultdict(Fraction)
    for domain, references in panels(study):
        print(domain, "starting with", references[0]["title"])
        for field, other in (("first", "second"), ("second", "first")):
            available = fragment = 0
            scores: dict[str, Fraction] = defaultdict(Fraction)
            for r in references:
                title, label = r["title"], r[field]
                row = pages.get(title, ())
                available += any(occurrences(row, label))
                fragment += label in " ".join(row)
                choices, subsets = predictions[(domain, field, title)]
                alternate, _ = predictions[(domain, other, title)]
                for name, answers in choices.items():
                    scores[name] += credit(label, answers)
                    totals[name].add(answers, label, r[other])
                    if field == "first":
                        totals[name].pair(answers, alternate[name], label, r[other])
                partial(sizes, label, subsets)
                if details:
                    print(
                        title,
                        label,
                        "signed",
                        choices["signed"][:4],
                        "form",
                        choices["form"][:4],
                        "inside",
                        choices.get("inside", [])[:4],
                    )
            print(
                domain,
                field,
                "available",
                available,
                "including inside",
                fragment,
                {m: round(float(v), 3) for m, v in scores.items()},
            )
    print("examples", {n: round(float(s), 3) for n, s in sizes.items()})
    print("method       answered  ties unique   points    other changed both")
    for name, c in totals.items():
        print(
            f"{name:14} {c.answered:8} {c.tied:5} {c.unique:6}"
            f" {float(c.points):8.3f} {float(c.other):8.3f} {c.changed:7} {c.both:4}"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--audit", action="store_true")
    parser.add_argument("--study", choices=STUDIES, default="original")
    args = parser.parse_args()
    report(args.study, details=args.details)
    if args.audit:
        audit(args.study)
