"""Post-score checks on rare readings, eligibility and support concentration."""

from __future__ import annotations

import csv
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.movement_letters.shorter.discover import WORK
from ai.training.movement_letters.shorter.matrix import Matrix
from ai.training.movement_letters.shorter.propose import NEW
from ai.training.movement_letters.shorter.score import read, strata
from ai.training.movement_letters.shorter.validate import linked, statements

if TYPE_CHECKING:
    from ai.training.movement_letters.score import Outcome
    from ai.training.questions.panel import Words


def raw_input() -> dict[str, Words]:
    """Recover the initial units from the recorded prompts."""
    with (WORK / f"{NEW}.tsv").open(encoding="ascii") as file:
        return {
            r["uid"]: tuple(r["source"].split())
            for r in csv.DictReader(file, delimiter="\t")
        }


def cross(row: Words, book: Matrix, mode: str) -> Words:
    """Use the raw prefix for eligibility even if inferred boundaries disagree."""
    item = book.find(row)
    if not item or book.retain(item, mode):
        return ()
    return item.expand(book.choose(item, mode), question=True)


def concentration(book: Matrix, groups: dict[str, list[Outcome]]) -> None:
    """Count distinct following units, their dominant spellings and earlier uses."""
    inputs = raw_input()
    for label, rows in sorted(groups.items()):
        accepted = [q for q in rows if q.target.accepted]
        print(
            label,
            len(accepted),
            Counter(q.item.text[0].casefold() for q in accepted).most_common(4),
        )
        if not label.startswith("alternate-"):
            continue
        h = label.split("-")[1]
        observed: Counter[str] = Counter()
        correct: Counter[str] = Counter()
        missing: Counter[bool] = Counter()
        for q in accepted:
            item = book.find(inputs[q.item.uid])
            if not item or book.choose(item, "matrix") != h:
                raise ValueError("Different proposed reading")
            u = item.rest[0]
            observed[u] += 1
            matched = q.hit("matrix")
            if matched:
                correct[u] += 1
            if not book.witness[item.x + " " + h][u]:
                missing[matched] += 1
        print(
            h,
            len(observed),
            observed.most_common(5),
            len(correct),
            correct.most_common(5),
        )
        print("No paired U", missing[True], missing.total())


def uncoupled(book: Matrix, groups: dict[str, list[Outcome]]) -> None:
    """Apply the stronger selection and retention checks even on raw prefixes."""
    inputs = raw_input()
    for mode in ("matrix", "guard"):
        for label, rows in sorted(groups.items()):
            changes: Counter[str] = Counter()
            for q in rows:
                result = cross(inputs[q.item.uid], book, mode)
                alternative = " ".join(result) or q.proposals["nested"]
                changed = q._replace(proposals={mode: alternative})
                changes["extra"] += alternative != q.proposals[mode]
                changes["gain"] += changed.hit(mode) and not q.hit(mode)
                changes["loss"] += q.hit(mode) and not changed.hit(mode)
            if changes["extra"]:
                print(mode, label, dict(changes))


def comparisons(book: Matrix) -> None:
    """Check the same contrast among already-linked spellings."""
    entries = linked("test", statements("test"))
    changes: Counter[str] = Counter()
    for entry in entries.values():
        row = entry.source.row
        eligible = {"".join(t) for t in entry.targets}
        answers = {
            k: book.answer(row, k, question=False) for k in ("matrix", "raw", "pool")
        }
        possible = book.find(row)
        if possible:
            answers["unrestricted"] = possible.expand(
                book.choose(possible, "matrix"), question=False
            )
        for method, s in answers.items():
            hit = "".join(s) in eligible
            changes[method] += hit
            reference = "".join(answers["matrix"]) in eligible
            changes[method + " only"] += hit and not reference
            changes["matrix over " + method] += reference and not hit
    print(len(entries), dict(changes))


def inspect(book: Matrix, raw: dict[str, Words], ids: list[str]) -> None:
    """Explain a request with both origins and the positions on either side."""
    for uid in ids:
        q = book.find(raw[uid])
        if not q:
            continue
        u = q.rest[0]
        print(
            uid,
            q.body,
            u,
            book.held[q.body],
            book.forms[q.body].total(),
            book.before[u],
            book.after[u],
        )
        for h in sorted(book.pool[q.x]):
            print(
                h, book.pool[q.x][h], book.witness[q.x + " " + h][u], book.first[h][u]
            )


if __name__ == "__main__":
    matrix = Matrix.load()
    sections, _ = strata(NEW, read(NEW))
    concentration(matrix, sections)
    uncoupled(matrix, sections)
    comparisons(matrix)
    inspect(matrix, raw_input(), ["8513697", "9009578", "10683251", "2538956"])
