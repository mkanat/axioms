"""Check the sources of fresh descriptions after the independent inventory."""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from contextlib import ExitStack
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.descriptions.lookup import Descriptions
from ai.training.descriptions.write.direction.paths import prove
from ai.training.descriptions.write.direction.run import events
from ai.training.descriptions.write.encode import root
from ai.training.descriptions.write.moves import by_page
from ai.training.descriptions.write.run import CHECKS, digest
from ai.training.descriptions.write.score import Answer, articles, trial, verify

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path
    from typing import TextIO

    from ai.training.descriptions.write.direction.paths import Trace
    from ai.training.descriptions.write.direction.run import Detail
    from ai.training.descriptions.write.score import Words

RULES = (
    "open_left_raw",
    "open_right_raw",
    "parallel_raw",
    "open_left",
    "open_right",
    "parallel",
)
FIELDS = ("train_description", "inside_description", "prose", "local")


class Target(NamedTuple):
    """Characterize availability without consulting which answer won."""

    inventory: tuple[int, ...]
    missing_pair: bool
    pieces: int

    def fresh(self) -> bool:
        """Require no whole or interval witness in any checked source."""
        return not any(self.inventory)


class Case(NamedTuple):
    """Keep the outcome of all six reserved decisions on one article."""

    page: int
    target: Target
    words: Words
    votes: dict[str, Answer]
    details: dict[str, Detail]
    fresh: set[str]
    sources: tuple[int, ...]


def opportunities(f: TextIO) -> Iterator[Target]:
    """Read the reference inventory in ordinal order."""
    for i, row in enumerate(csv.DictReader(f, delimiter="\t")):
        if int(row["ordinal"]) != i:
            raise ValueError("Misordered reference")
        yield Target(
            tuple(int(row[k]) for k in FIELDS),
            bool(int(row["absent_pair"])),
            int(row["pieces"]),
        )


def catalog(answers: Path, path: Path) -> None:
    """Require the external exposure digest to name this exact submitted reply."""
    seal = path.with_suffix(".sha256")
    verify(seal)
    if (
        f"{digest(answers)}  {answers}"
        not in seal.read_text(encoding="utf-8").splitlines()
    ):
        raise ValueError("Inventory is for a different writer")


def fresh(row: str, page: int, target: Target) -> bool:
    """Cross-check the reference in every proposal inventory."""
    i, k, *numbers = map(int, row.split("\t"))
    if (i, k) != (page, 0) or tuple(numbers[4:]) != target.inventory:
        raise ValueError(("Misaligned inventory", page))
    return not any(numbers[:4])


class Ballots:
    """Read the evidence and six answer files together."""

    def __init__(self, stack: ExitStack, base: Path, split: str) -> None:
        """Verify all original manifests before scoring."""
        folder = base / "direction"
        verify(base / f"{split}.blank.sha256")
        verify(folder / f"{split}.blank.sha256")
        self.details = stack.enter_context(
            (folder / f"{split}.blank.events.tsv").open(encoding="utf-8")
        )
        evidence = stack.enter_context(
            (base / f"{split}.evidence.tsv").open(encoding="utf-8")
        )
        self.evidence = by_page(evidence)
        self.votes: dict[str, TextIO] = {}
        self.catalogs: dict[str, TextIO] = {}
        for name in RULES:
            answer = folder / f"{split}.{name}.blank.tsv"
            known = CHECKS / f"{split}.{name}.exposure.tsv"
            catalog(answer, known)
            self.votes[name] = stack.enter_context(answer.open(encoding="utf-8"))
            f = stack.enter_context(known.open(encoding="utf-8"))
            if next(f).rstrip("\n").split("\t") != [
                "ordinal",
                "cut",
                *FIELDS,
                *("truth_" + k for k in FIELDS),
            ]:
                raise ValueError("Unexpected inventory fields")
            self.catalogs[name] = f

    def contributors(self, page: int, n: int) -> tuple[int, ...]:
        """Supply the exact original order, which determines how ties were broken."""
        if not n:
            return ()
        r, rows = next(self.evidence)
        pages = tuple(int(row.split("\t", 2)[1]) for row in rows)
        if r != page or len(pages) != n or len(set(pages)) != n:
            raise ValueError("Misaligned supporters")
        return pages

    def read(self, page: int, target: Target, words: Words) -> Case:
        """Read the same row everywhere even if it will be excluded during scoring."""
        r, cut, *fields = map(int, next(self.details).split())
        details = events(fields)
        if (r, cut) != (page, 0):
            raise ValueError("Wrong article")
        answers = trial(self.votes, page, 0)
        unseen = {
            k
            for k, f in self.catalogs.items()
            if fresh(next(f), page, target)
            and answers[k].state == "end"
            and answers[k].words
        }
        sources = self.contributors(page, details["open_left_raw"].pages)
        return Case(page, target, words, answers, details, unseen, sources)

    def finish(self) -> None:
        """Require all streams to be exhausted."""
        files = [*self.votes.values(), *self.catalogs.values(), self.details]
        if any(f.readline() for f in files) or next(self.evidence, None):
            raise ValueError("Unexpected extra evidence")


@dataclass(slots=True)
class Count:
    """Aggregate availability, successful answers and changes of witness."""

    figures: Counter[str] = field(default_factory=Counter)
    distinct: set[Words] = field(default_factory=set)
    successful: set[Words] = field(default_factory=set)

    def add(self, row: Case, name: str, trace: Trace | None) -> None:
        """Record both directions of novelty and their intersection."""
        answer = row.votes[name]
        hit = int(answer == Answer("end", row.words))
        local = row.details[name].new
        unseen = int(name in row.fresh)
        if hit and bool(unseen) != row.target.fresh():
            raise ValueError("Unseen answer disagrees with target")
        if unseen:
            self.distinct.add(answer.words)
            if hit:
                self.successful.add(answer.words)
        letters = all(w.isalpha() for w in answer.words)
        self.figures.update(
            {
                "pairs": 1,
                "exact": hit,
                "unseen_target": int(row.target.fresh()),
                "local": local,
                "local_exact": local * hit,
                "unseen": unseen,
                "unseen_exact": unseen * hit,
                "both": local * unseen,
                "both_exact": local * unseen * hit,
                "letters": unseen * letters,
                "letters_exact": unseen * letters * hit,
                "missing_pair_exact": unseen * row.target.missing_pair * hit,
                "three_pieces_exact": unseen * int(row.target.pieces >= 3) * hit,
            }
        )
        if trace is not None:
            if not local or not unseen or not name.endswith("_raw"):
                raise ValueError("Unexpected unmodified source")
            if name != "parallel_raw" and hit and row.target.missing_pair:
                raise ValueError("Missing a required pair")
            self.path(trace, hit)

    def path(self, trace: Trace, exact: int) -> None:
        """Separate frequent, rare and terminal transfers."""
        for group, flag in [
            ("two", trace.length() == 2),
            ("three_plus", trace.length() >= 3),
            ("extra_end", trace.closing()),
            ("single_support", trace.least == 1),
        ]:
            self.figures[group] += int(flag)
            self.figures[group + "_exact"] += exact * flag

    def report(self, name: str) -> dict[str, str | int]:
        """Count distinct published wordings as well as articles."""
        return {
            "rule": name,
            **self.figures,
            "unique": len(self.distinct),
            "unique_exact": len(self.successful),
        }


def witness(
    text: Descriptions, case: Case, totals: dict[str, Count], out: TextIO
) -> None:
    """Load short descriptions only for the pages needing a proof."""
    sources: dict[int, Words] = {}
    for rule in RULES:
        trace = None
        if rule.endswith("_raw") and rule in case.fresh:
            if not sources:
                sources = {
                    r: tuple(text.text(r).casefold().split()) for r in case.sources
                }
            words = case.votes[rule].words
            trace = prove(sources, words, rule)
            print(
                case.page,
                rule,
                int(words == case.words),
                int(all(w.isalpha() for w in words)),
                trace.length(),
                int(trace.closing()),
                trace.least,
                " ".join(f"{a},{b},{r}" for a, b, r in trace.runs),
                sep="\t",
                file=out,
            )
        totals[rule].add(case, rule, trace)


def score(base: Path, split: str) -> dict[str, Count]:
    """Consume and validate the issued reports, then publish counts only."""
    folder = base / "direction"
    counts = {k: Count() for k in RULES}
    with ExitStack() as stack:
        text = stack.enter_context(Descriptions("train"))
        ballots = Ballots(stack, base, split)
        targets = stack.enter_context(
            (CHECKS / f"{split}.truth.tsv").open(encoding="utf-8")
        )
        proof = stack.enter_context(
            (folder / f"{split}.paths.tsv").open("w", encoding="utf-8")
        )
        print(
            "ordinal\trule\texact\tletters\truns\textra_end\tminimum\tsegments",
            file=proof,
        )
        inputs = zip(opportunities(targets), articles(split), strict=True)
        for page, (profile, (paragraph, short)) in enumerate(inputs):
            row = ballots.read(page, profile, short)
            if paragraph and short:
                witness(text, row, counts, proof)
        ballots.finish()
    records = [v.report(k) for k, v in counts.items()]
    columns = list(dict.fromkeys(key for row in records for key in row))
    with (folder / f"{split}.novel.tsv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, columns, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    args = parser.parse_args()
    for method, result in score(root(pilot=False), args.split).items():
        print(result.report(method))
