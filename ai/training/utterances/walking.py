"""Read every case where changing the origin again alters a proposed ending."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.utterances.matrix import WIDTH, Matrix, Proposal
from ai.training.utterances.measure import cases, sources
from ai.training.utterances.observe import DATA, OUT
from ai.training.utterances.readings import Display, distribute, merge, prepare
from ai.training.utterances.study import panel

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.utterances.measure import Row
    from ai.training.utterances.study import Trial

SLOTS = 14
FOLDER = OUT / "walk-readers"
KEY = Path(__file__).with_name("walk-ratings.tsv")
RULES = ("copy", "oneway", "walk", "reference")
CHECKS = ("all", "one away", "two away", "unsigned", "together", "origin")


class Step(NamedTuple):
    """A pair of answers sharing a source and diverging on the next origin."""

    q: Trial
    row: Row

    def kind(self) -> str:
        """Distinguish adding a change, undoing one and replacing it again."""
        shifts = set()
        copied, prior, later = (self.row[name].split() for name in RULES[:3])
        for u, v, w in zip(copied, prior, later, strict=True):
            if v == w:
                continue
            if u == v:
                shifts.add("add")
            elif u == w:
                shifts.add("undo")
            else:
                shifts.add("replace")
        return next(iter(shifts)) if len(shifts) == 1 else "mixed"

    def displays(self) -> Iterator[Display]:
        """Show the prompt and one ending as a standalone utterance."""
        for rule in RULES:
            ending = self.q.target if rule == "reference" else self.row[rule]
            text = self.q.prompt + " " + ending
            code = sha256(text.encode()).hexdigest()[:14]
            yield Display("walk", self.q.uid, rule, code, text)


def steps(split: str) -> Iterator[Step]:
    """Impose no selection on target, correctness, length, novelty or owner."""
    for q, r in cases(OUT, panel(split, WIDTH), split + "-4", earlier=False):
        if r["walk"] != r["oneway"]:
            yield Step(q, r)


def displays() -> Iterator[Display]:
    """Deduplicate the same alternatives as in the earlier studies."""
    for item in steps("test"):
        yield from item.displays()


def family(book: Index, step: Step) -> tuple[Proposal, Proposal]:
    """Include the original word and every position differing under any rule."""
    q, row = step
    first = Proposal.create(book, q.prompt, row["copy"], row["oneway"], int(row["at"]))
    second = Proposal.create(book, q.prompt, row["oneway"], row["walk"], int(row["at"]))
    return first._replace(
        positions=tuple(sorted(set(first.positions + second.positions)))
    ), second


def alternatives(matrix: Matrix, original: Proposal, step: Proposal) -> dict[str, str]:
    """Compare the three whole utterances where the two projections diverge."""
    candidates = {
        "walk": step.changed,
        "oneway": original.changed,
        "copy": original.original,
    }
    counts = {
        name: matrix.missing(words, original) for name, words in candidates.items()
    }
    return {
        "three " + key: min(candidates, key=lambda k, key=key: counts[k][key])
        for key in CHECKS
    }


def decisions(tasks: list[Step]) -> Iterator[dict[str, str]]:
    """Move the origin again only when the signed positions improve."""
    book = Index(DATA / "index")
    proposals = [family(book, item) for item in tasks]
    matrix = Matrix(
        q
        for old, new in proposals
        for q in (old, new._replace(positions=old.positions))
    )
    matrix.train(book)
    for original, q in proposals:
        before = matrix.missing(q.original, q)
        after = matrix.missing(q.changed, q)
        choices = {r: r for r in RULES}
        for rule in CHECKS:
            choices["fewer " + rule] = (
                "walk" if after[rule] < before[rule] else "oneway"
            )
            choices["no more " + rule] = (
                "walk" if after[rule] <= before[rule] else "oneway"
            )
        yield {**choices, **alternatives(matrix, original, q)}


def score(c: Counter[str], row: Step, rule: str, ratings: dict[str, int]) -> None:
    """Check exact responses separately from natural readings of the alternatives."""
    answers = {**row.row, "reference": row.q.target}
    c["n"] += 1
    c["walk"] += rule == "walk"
    original = answers["oneway"] == row.q.target
    exact = answers[rule] == row.q.target
    c["exact"] += exact
    c["gain"] += exact and not original
    c["loss"] += original and not exact
    if ratings:
        earlier = ratings["oneway"] == 2
        c["natural"] += ratings[rule] == 2
        c["plausible"] += ratings[rule] > 0
        c["natural gain"] += ratings[rule] == 2 and not earlier
        c["natural loss"] += ratings[rule] != 2 and earlier
        c["gain over copy"] += ratings[rule] == 2 and ratings["copy"] != 2
        c["loss against copy"] += ratings[rule] != 2 and ratings["copy"] == 2


def grades(path: Path = KEY) -> dict[str, int]:
    """Require a valid pair of scores for every display and no others."""
    scores = {}
    agreed = 0
    for line in path.read_text(encoding="utf-8").splitlines():
        code, left, right = line.split()
        if code in scores or not {left, right} <= {"0", "1", "2"}:
            raise ValueError("Invalid scores")
        scores[code] = min(int(left), int(right))
        agreed += left == right
    print("Agreed", agreed, "of", len(scores))
    return scores


def report(split: str) -> None:
    """Distinguish different contributors and nearby entries from the full panel."""
    items = list(steps(split))
    owners = sources(DATA, {int(item.row["row"]) for item in items})
    scores = grades() if split == "test" else {}
    records: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    used = set()
    for entry, moves in zip(items, decisions(items), strict=True):
        origin = owners[int(entry.row["row"])]
        eligible = (
            entry.q.owner != origin.owner
            and r"\N" not in {entry.q.owner, origin.owner}
            and abs(entry.q.uid - origin.uid) >= 100
        )
        ratings = {}
        if scores:
            for display in entry.displays():
                used.add(display.code)
                ratings[display.method] = scores[display.code]
        for name, method in moves.items():
            score(records[("all", name)], entry, method, ratings)
            if eligible:
                score(records[("different", name)], entry, method, ratings)
            if name in RULES:
                score(records[(entry.kind(), name)], entry, method, ratings)
    if used != scores.keys():
        raise ValueError("Missing judgments")
    for key, counts in records.items():
        print(*key, dict(counts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=("prepare", "merge", "dev", "test"))
    task = parser.parse_args().task
    if task == "prepare":
        prepare(distribute(displays(), SLOTS), FOLDER)
    elif task == "merge":
        merge(distribute(displays(), SLOTS), FOLDER, KEY)
    else:
        report(task)
