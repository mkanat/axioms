"""Score the sealed searches with and without the independently linked page."""

from __future__ import annotations

import argparse
import csv
import hashlib
from collections import defaultdict
from dataclasses import asdict, dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.align import score
from ai.training.simple.align.ledger import METHODS, MISSING, labels
from ai.training.simple.align.open import search, support
from ai.training.simple.align.open.cache import STUDY
from ai.training.simple.align.prepare import COHORTS, DATA, LANGS, WORK, Name

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.simple.align.open.support import Ballots


class Question(NamedTuple):
    """Pairing and difficulty labels outside the matcher."""

    source: int
    target: int
    cohort: str
    groups: tuple[str, ...]


def repeated(data: Path, part: str, cache: Path) -> set[Name]:
    """Check both complete introductions against the extra alternatives."""
    wanted: defaultdict[bytes, list[Name]] = defaultdict(list)
    for cohort in COHORTS:
        base = data if cohort == "same" else data / cohort
        for lang in LANGS:
            with (base / f"{part}.{lang}.txt").open("rb") as rows:
                for j, line in enumerate(rows):
                    text = line.removesuffix(b"\n").decode().casefold().encode()
                    if text:
                        wanted[hashlib.sha256(text).digest()].append(
                            Name(part, cohort, j)
                        )
    answer: set[Name] = set()
    with (cache / "exposure").open("rb") as f:
        while block := f.read(1 << 20):
            for i in range(0, len(block), 32):
                hit = wanted.get(block[i : i + 32])
                if hit:
                    answer.update(hit)
    return answer


def questions(
    data: Path, part: str, original: Path, study: Path
) -> tuple[list[Question], int]:
    """Open the keys after verifying every output for both projections."""
    out = study / part / "out"
    search.verify(out)
    queries = list(memoryview((out / "queries").read_bytes()).cast("I"))
    simple = labels(original / "key" / "simple")
    english = {name: i for i, name in enumerate(labels(original / "key" / "en"))}
    if queries != [i for i, k in enumerate(simple) if k.part == part]:
        raise ValueError("Incorrect question membership")
    if len(simple) != len(english) or set(simple) != english.keys():
        raise ValueError("Incomplete answer key")
    direct = score.inputs(part, data)
    extra = repeated(data, part, study / "cache")
    result = []
    for j in queries:
        name = simple[j]
        groups = list(direct[name])
        if name in extra:
            groups.append("added_exposure")
        elif "training" not in groups and "missing" not in groups:
            groups.append("fresh")
            if "separate" in groups:
                groups.append("separate_fresh")
        result.append(Question(j, english[name], name.cohort, tuple(groups)))
    return result, len(simple)


def verify_direct(
    original: Path, mask: str, queries: list[Question], votes: list[Ballots]
) -> None:
    """Validate all original choices before comparing the enlarged study."""
    piles = []
    with (original / "out" / f"{mask}.sha256").open(encoding="utf-8") as hashes:
        for line, lang in zip(hashes, LANGS, strict=True):
            data = (original / "out" / f"{mask}.{lang}").read_bytes()
            if hashlib.sha256(data).hexdigest() != line.split()[0]:
                raise ValueError("Changed direct predictions")
            piles.append(memoryview(data).cast("I"))
    for query, ballot in zip(queries, votes, strict=True):
        support.direct(ballot, query.source, piles[1], piles[0])


@dataclass(slots=True)
class Counts(score.Counts):
    """Add wins by outsiders and stronger reciprocal restrictions."""

    outsider: int = 0
    mutual4: int = 0
    mutual4_correct: int = 0
    mutual8: int = 0
    mutual8_correct: int = 0

    def record(self, event: score.Event, *, outside: bool) -> None:
        """Use exactly the direct ledger's convention for the common fields."""
        self.add(event)
        self.outsider += outside
        if event.mutual:
            n = event.top >> 48
            if n >= 4:
                self.mutual4 += 1
                self.mutual4_correct += event.hit
            if n >= 8:
                self.mutual8 += 1
                self.mutual8_correct += event.hit


@dataclass(slots=True)
class Changes:
    """Track both directions of change between rankings on identical queries."""

    n: int = 0
    before: int = 0
    after: int = 0
    lost: int = 0
    gained: int = 0


TRANSITIONS = (
    ("paired", "fixed_base"),
    ("fixed_base", "fixed"),
    ("paired", "fixed"),
    ("paired", "scaled_base"),
    ("scaled_base", "scaled"),
    ("paired", "scaled"),
    ("fixed", "scaled"),
)


def event(answer: Ballots, method: int, target: int, true: int) -> score.Event:
    """Verify linked support, unique winners and ties on each individual query."""
    vote = answer.votes[method]
    hit = vote.row == target
    if true > vote.rank or (hit and (not true or vote.rank != true)):
        raise ValueError("Winner disagrees with linked score")
    if true and vote.rank == true and not hit and vote.ties == 1:
        raise ValueError("Unique best linked target missing from selection")
    main = answer.votes[0]
    mutual = method == 0 and answer.mutual
    return score.Event(
        answer.links,
        vote.rank,
        true,
        hit,
        main.row == target,
        main.row != vote.row,
        vote.ties,
        mutual,
        mutual and vote.rank >> 48 >= 2,
    )


type Key = tuple[str, str, str, str, str]


class Tables:
    """Keep every diagnostic group separate, including absent targets."""

    def __init__(self) -> None:
        """Accumulate counts only, leaving proportions to the readout."""
        self.rows: defaultdict[Key, Counts] = defaultdict(Counts)
        self.changes: defaultdict[Key, Changes] = defaultdict(Changes)

    def record(
        self,
        mask: str,
        query: Question,
        answers: dict[str, Ballots],
        truth: tuple[tuple[int, ...], ...],
        first: int,
    ) -> None:
        """Evaluate all alternatives against the identical hidden correspondence."""
        for condition, outcome in answers.items():
            scores = truth[support.RULES[condition]]
            conditions = [condition]
            if condition == "dropout":
                if query.target % 2:
                    conditions.append("dropout_absent")
                    scores = (0,) * len(METHODS)
                else:
                    conditions.append("dropout_present")
            panels = [
                (mask, c, cohort, group)
                for c in conditions
                for cohort in ("both", query.cohort)
                for group in query.groups
            ]
            for k, method in enumerate(METHODS):
                value = event(outcome, k, query.target, scores[k])
                outside = first <= outcome.votes[k].row < MISSING
                for key in panels:
                    self.rows[(*key, method)].record(value, outside=outside)
        self.compare(mask, query, answers)

    def compare(self, mask: str, query: Question, answers: dict[str, Ballots]) -> None:
        """Count paired changes and check base-to-full monotonicity."""
        for start, end in TRANSITIONS:
            pair = f"{start}/{end}"
            for k, method in enumerate(METHODS):
                before = answers[start].votes[k].row == query.target
                after = answers[end].votes[k].row == query.target
                if start.endswith("_base") and after and not before:
                    raise ValueError("Added rows improved an unchanged score")
                for cohort in ("both", query.cohort):
                    for group in query.groups:
                        x = self.changes[(mask, pair, cohort, group, method)]
                        x.n += 1
                        x.before += before
                        x.after += after
                        x.lost += before and not after
                        x.gained += after and not before

    def save(self, folder: Path) -> None:
        """Publish numerical evidence with reverse checks limited to places."""
        header = ("projection", "condition", "cohort", "group", "method")
        with (folder / "report.tsv").open("w", encoding="utf-8") as f:
            writer = csv.writer(f, delimiter="\t", lineterminator="\n")
            writer.writerow([*header, *asdict(Counts())])
            for key, row in sorted(self.rows.items()):
                main = self.rows[(*key[:4], "places")]
                if main.correct != row.correct + row.favor_places - row.favor_this:
                    raise ValueError("Unbalanced method comparison")
                row.split_credit = round(row.split_credit, 6)
                fields = [
                    ""
                    if key[-1] != "places" and name.startswith(("mutual", "strict"))
                    else value
                    for name, value in asdict(row).items()
                ]
                writer.writerow([*key, *fields])
        with (folder / "transitions.tsv").open("w", encoding="utf-8") as f:
            writer = csv.writer(f, delimiter="\t", lineterminator="\n")
            writer.writerow([*header, *asdict(Changes())])
            for key, change in sorted(self.changes.items()):
                if change.before + change.gained != change.after + change.lost:
                    raise ValueError("Unbalanced pool comparison")
                writer.writerow([*key, *asdict(change).values()])


def run(part: str, data: Path = DATA, work: Path = WORK, study: Path = STUDY) -> None:
    """Validate all direct choices and publish counts for this split alone."""
    original = work / part
    out = study / part / "out"
    queries, first = questions(data, part, original, study)
    english = support.selected(original, "en", [q.target for q in queries])
    simple = support.selected(original, "simple", [q.source for q in queries])
    tables = Tables()
    for mask in search.PROJECTIONS:
        ballots = {
            k: support.load(out, f"{mask}.{k}", len(queries)) for k in search.CONDITIONS
        }
        verify_direct(original, mask, queries, ballots["paired"])
        weights = support.read_weights(out / f"{mask}.origins")
        for j, query in enumerate(queries):
            a = support.spelling(english[j], hidden=mask == "hidden")
            b = support.spelling(simple[j], hidden=mask == "hidden")
            true = support.target(a, b, weights)
            tables.record(
                mask, query, {k: v[j] for k, v in ballots.items()}, true, first
            )
        print(mask, len(queries), "questions checked", flush=True)
    tables.save(study / part)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=search.TRIALS)
    args = parser.parse_args()
    run(args.part)
