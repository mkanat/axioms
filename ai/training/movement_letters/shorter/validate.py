"""Use the old tokenization and translation links solely to check expansions."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.tatoeba import DEST
from ai.training.movement_letters.boundaries import Division, compare
from ai.training.movement_letters.cuts import units
from ai.training.movement_letters.motions import LETTERS
from ai.training.movement_letters.panels import project
from ai.training.movement_letters.shorter.matrix import PROCEDURES, Matrix

if TYPE_CHECKING:
    from ai.training.questions.panel import Words

TRIGGERS = ("raw", "first", "edge", "pool")


class Statement(NamedTuple):
    """A period-ending test input, original tokens and inferred letter divisions."""

    tokens: Words
    row: Words

    @property
    def joined(self) -> str:
        """Find exactly one original initial apostrophe joining two letter runs."""
        a, _, x = self.tokens[0].partition("'")
        return a + x if a.isalpha() and x.isalpha() else ""


def statements(split: str) -> dict[str, Statement]:
    """Keep every nonempty division ending in an original period."""
    data = {}
    with (
        (DEST / f"{split}.txt").open(encoding="utf-8") as source,
        (DEST / f"{split}.ids").open(encoding="ascii") as ids,
    ):
        for line, uid, row in zip(source, ids, units(split), strict=True):
            if row and line.endswith(".\n"):
                data[uid.strip()] = Statement(tuple(line.casefold().split()), row)
    return data


def divisions(rows: dict[str, Statement], book: Matrix) -> None:
    """Compare recovery of an initial joined token and all edges changed by AX."""
    all_totals: Counter[str] = Counter()
    results: dict[str, Counter[str]] = {k: Counter() for k in TRIGGERS}
    for text in rows.values():
        observed = text.joined
        all_totals["joined"] += bool(observed)
        all_totals["known"] += observed in book.starts
        row = text.row
        item = book.find(row)
        if not item:
            continue
        original = project(text.tokens)[:-1]
        if "".join(original) != "".join(row):
            raise ValueError("Incorrect prompt")
        row_after = (item.body, *item.rest)
        for mode in TRIGGERS:
            if book.candidate(row, item, mode):
                counts = results[mode]
                counts["recognized"] += 1
                counts["matched"] += observed == item.body
                if row != row_after:
                    compare(
                        counts,
                        Division.of(original),
                        Division.of(row),
                        Division.of(row_after),
                    )
    print("Period-ending inputs", len(rows), dict(all_totals))
    for mode, scores in results.items():
        print(mode, dict(scores))


class Linked(NamedTuple):
    """All attested expansions of one spelling in this held-out split."""

    source: Statement
    targets: set[Words]
    strong: set[Words]


def linked(split: str, data: dict[str, Statement]) -> dict[str, Linked]:
    """Require A'X T . versus A H T . with the same remaining tokens."""
    result: dict[str, Linked] = {}
    with (DEST / f"{split}.links").open(encoding="ascii") as rows:
        for line in rows:
            left, right, direct, n = line.split()
            if left not in data or right not in data:
                continue
            x, y = sorted((data[left], data[right]), key=lambda item: len(item.tokens))
            if (
                not x.joined
                or x.tokens[1:] != y.tokens[2:]
                or x.tokens[0].partition("'")[0] != y.tokens[0]
                or not y.tokens[1].isalpha()
            ):
                continue
            entry = result.setdefault("".join(x.row), Linked(x, set(), set()))
            target = project(y.tokens)
            entry.targets.add(target)
            if int(direct) or int(n) >= 2:
                entry.strong.add(target)
    return result


def evaluate(items: dict[str, Linked], book: Matrix) -> None:
    """Measure verbatim expanded statements against every linked candidate."""
    seen = Counter()
    text = (LETTERS / "train.letters").read_bytes().lower()
    counts: dict[tuple[str, str], Counter[str]] = {}
    for identity, entry in items.items():
        row = entry.source.row
        old = project(entry.source.tokens)[:-1]
        expected = entry.targets
        seen[tuple(sorted(t[1] for t in expected))] += 1
        targets = {"all": expected}
        if entry.strong:
            targets["strong"] = entry.strong
        if identity.encode("ascii") not in text and not any(
            "".join(r[:-1]).encode("ascii") in text for r in expected
        ):
            targets["unseen"] = expected
        for m in (*PROCEDURES, "given"):
            answer = book.answer(
                old if m == "given" else row,
                "guard" if m == "given" else m,
                question=False,
            )
            for cohort, goal in targets.items():
                values = counts.setdefault((m, cohort), Counter())
                exact = "".join(answer) in {"".join(t) for t in goal}
                values["eligible"] += 1
                values["offered"] += bool(answer)
                values["letters"] += exact
                values["words"] += answer in goal
                if len(goal) == 1:
                    h = next(iter(goal))[1]
                    values["hit_" + h] += exact
    print("Linked expansions", seen.total(), seen.most_common())
    for k, c in counts.items():
        print(*k, dict(c))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    matrix = Matrix.load()
    inputs = statements(args.split)
    divisions(inputs, matrix)
    evaluate(linked(args.split, inputs), matrix)
