"""Score intermediate names, final answers and complete chains separately."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from typing import TYPE_CHECKING

from ai.training.chains.links import mentions, winners
from ai.training.chains.run import (
    DOMAINS,
    PANEL,
    ROLES,
    lookup,
    output,
    questions,
    solve,
    years,
)
from ai.training.corpus.encyclopedia import tokenize
from ai.training.relations.run import demos, records
from ai.training.relations.score import credit
from ai.training.relations.transfer import WIDTH, occurrences

if TYPE_CHECKING:
    from collections.abc import Iterator, Mapping

    from ai.training.chains.links import Chain, Predictions, Relation
    from ai.training.chains.run import Results
    from ai.training.relations.transfer import Row


@dataclass(frozen=True)
class Question:
    """One of two different questions about the same work."""

    domain: str
    title: str
    person: str
    role: str
    year: str


def answers(*, dev: bool) -> Iterator[Question]:
    """Use creator references alone on the development panel."""
    for domain in DOMAINS:
        if dev:
            for r in records(f"{domain}.answers"):
                for role in ROLES:
                    yield Question(domain, r["title"], r["first"], role, "")
        else:
            path = PANEL / f"{domain}.answers.tsv"
            header, *rows = path.read_text(encoding="utf-8").splitlines()
            if header.split() != ["title", "person", "birth", "death"]:
                raise ValueError("Unexpected reference fields")
            for line in rows:
                x, y, birth, death = map(tokenize, line.split("\t"))
                yield Question(domain, x, y, "birth", birth)
                yield Question(domain, x, y, "death", death)


def frozen(*, dev: bool) -> dict[tuple[str, str], Results]:
    """Require every query exactly once, including all misses."""
    results = {}
    with output(dev=dev).open(encoding="utf-8") as rows:
        for line in rows:
            domain, title, result = json.loads(line)
            if (domain, title) in results:
                raise ValueError("Duplicate prediction")
            results[(domain, title)] = result
    if list(results) != questions(dev=dev):
        raise ValueError("Predictions and queries do not correspond")
    return results


def groups(
    q: Question, pages: Mapping[str, Row], second: Relation, counts: Counter[str]
) -> set[str]:
    """Check available evidence without using any guessed answer."""
    work = pages.get(q.title, ())
    article = pages.get(q.person, ())
    seen = {
        "work": bool(work),
        "span": len(q.person.split()) <= WIDTH and any(occurrences(work, q.person)),
        "article": bool(article) and q.person != q.title,
        "mentioned": mentions(q.title, article),
    }
    flags = {"all", q.domain, q.role} | {key for key, ok in seen.items() if ok}
    if {"span", "article"} <= flags:
        flags.add("linked")
    if not q.year:
        return flags
    examples = demos(q.domain, "first") + demos("composers", ROLES[q.role])
    visible = " ".join(w for row in examples for w in row)
    if q.year in q.title or q.year in " ".join(work):
        flags.add("in_work")
    if q.year in visible:
        flags.add("in_examples")
    if counts[q.year] > 1:
        flags.add("repeated")
    if not flags.intersection(("in_work", "in_examples")):
        flags.add("hidden")
    if q.year in article:
        flags.add("whole")
    dates = Counter(text for _, _, text in second.compatible(article))
    if len(dates) > 2:
        flags.add("many")
    if q.year in dates:
        flags.add("usable")
    if {"linked", "usable"} <= flags:
        flags.add("available")
        if not flags.intersection(("in_work", "in_examples", "mentioned")):
            flags.add("strict")
            if "repeated" not in flags:
                flags.add("distinct")
    return flags


@dataclass
class Case:
    """Attach references only after loading the complete frozen predictions."""

    q: Question
    methods: Predictions
    flags: set[str]


def cases(*, dev: bool, controls: bool = False) -> Iterator[Case]:
    """Add one diagnostic using the known intermediate as an input."""
    predictions = frozen(dev=dev)
    if controls:
        for d, t, result in solve(questions(dev=dev), controls=True):
            for role, extra in result.items():
                predictions[(d, t)][role].update(extra)
    refs = list(answers(dev=dev))
    if [(q.domain, q.title, q.role) for q in refs] != [
        (d, t, role) for d, t in predictions for role in ROLES
    ]:
        raise ValueError("Reference and prediction keys differ")
    keys = {name for q in refs for name in (q.title, q.person)}
    pages = lookup(keys | {t for t, _ in demos("composers", "first")})
    dates = years(pages)
    counts = Counter(q.year for q in refs)
    for q in refs:
        methods = predictions[(q.domain, q.title)][q.role]
        second = dates[q.role]
        flags = groups(q, pages, second, counts)
        if len(methods["rotated_positive"]) > 1:
            flags.add("competing")
        if not dev:
            evidence = second.score(q.person, pages.get(q.person, ()))
            methods["oracle"] = [{q.person: winners(evidence["signed"])}]
        yield Case(q, methods, flags)


@dataclass
class Scores:
    """Split ties among intermediate names and then among that name's dates."""

    named: Fraction = Fraction()
    answered: Fraction = Fraction()
    person: Fraction = Fraction()
    date: Fraction = Fraction()
    path: Fraction = Fraction()

    def observe(self, q: Question, choices: list[Chain]) -> None:
        """Average equally over shifts in each rotation control."""
        for chain in choices:
            for name, values in chain.items():
                weight = Fraction(1, len(choices) * len(chain))
                point = credit(q.year, values)
                self.named += weight * bool(name)
                self.answered += weight * bool(values)
                self.person += weight * (name == q.person)
                self.date += weight * point
                self.path += weight * point * (name == q.person)


def report(data: list[Case], *, details: bool) -> None:
    """Report unconditional credit within the indicated denominator."""
    totals: dict[str, Scores] = defaultdict(Scores)
    exact: dict[str, Counter[str]] = defaultdict(Counter)
    for case in data:
        q = case.q
        for name, chains in case.methods.items():
            totals[name].observe(q, chains)
            if chains == [{q.person: [q.year]}]:
                exact[name][q.title] += 1
        if details:
            print(q.title, q.person, q.role, q.year, sorted(case.flags))
            for name in ("forward", "forward_form", "heading", "supported", "joint"):
                print(" ", name, case.methods[name][0])
    print(len(data), "questions", len({case.q.title for case in data}), "works")
    print("method             named  answered    person      date      path     both")
    for name, s in sorted(totals.items()):
        both = (
            "-"
            if name.startswith("rotated")
            else str(sum(k == 2 for k in exact[name].values()))
        )
        print(
            f"{name:17} {float(s.named):7.2f} {float(s.answered):9.2f} {float(s.person):9.2f}"
            f" {float(s.date):9.2f} {float(s.path):9.2f} {both:>8}"
        )


def main() -> None:
    """Use --group to examine a reported subset or their intersection."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dev", action="store_true", help="Only intermediate labels are known."
    )
    parser.add_argument("--details", action="store_true")
    parser.add_argument(
        "--controls", action="store_true", help="Also change just one link at a time."
    )
    parser.add_argument("--group", nargs="+", default=["all"])
    args = parser.parse_args()
    data = list(cases(dev=args.dev, controls=args.controls))
    counts = Counter(f for case in data for f in case.flags)
    print(dict(sorted(counts.items())))
    if args.dev:
        print("Development. Ignore the date, path and both columns.")
    report(
        [case for case in data if set(args.group) <= case.flags], details=args.details
    )


if __name__ == "__main__":
    main()
