"""Choose among leads with the same inferred name using other visible origins."""

from __future__ import annotations

import csv
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.corpus.encyclopedia import tokenize
from ai.training.definitions.evidence import selected
from ai.training.definitions.run import Corpus, rare
from ai.training.inferred.compare import read
from ai.training.inferred.prepare import OUT
from ai.training.subjects.report import comparisons, totals
from ai.training.subjects.run import Text, subject
from ai.training.subjects.study import contains, response

if TYPE_CHECKING:
    from ai.training.subjects.report import Response


def choose(book: Corpus, base: Response, options: list[int]) -> int:
    """Ignore the name itself. Prefer shared early and distinctive positions."""
    ids = book.table.encode(tokenize(base["prompt"]).split())
    name = set(book.table.encode(base["subject"].split()))
    cues = set(rare(book.table, ids)) - name
    other = set(ids) - name
    old = int(base["row"])

    def priority(row: int) -> tuple[int, int, bool, int]:
        lead = book.text(row)
        shared = len(cues.intersection(lead)) + len(cues.intersection(lead[:20]))
        return shared, len(other.intersection(lead)), row == old, -row

    return max(options, key=priority, default=old)


def replace(book: Corpus, text: Text, base: Response, row: int) -> Response:
    """Use the original Subjects procedure with a single lookup changed."""
    if row == int(base["row"]):
        return base
    words = tokenize(base["prompt"]).split()
    focus = subject(book, words, text.case)
    if not focus or focus.title != base["subject"] or book.names[row] != focus.title:
        raise ValueError("Changed subject")
    lookup = " ".join(words[focus.start : focus.start + focus.width])
    original = text.distinct.get(lookup)
    text.distinct[lookup] = row
    try:
        result = response(book, text, base["prompt"])
    finally:
        if original is None:
            del text.distinct[lookup]
        else:
            text.distinct[lookup] = original
    if result["combined"] != base["combined"] or int(result["row"]) != row:
        raise ValueError("Changed ranking or lookup")
    return {**base, **result}


def alternatives(
    book: Corpus,
    text: Text,
    base: Response,
    options: list[int],
    labels: dict[int, str],
) -> dict[str, Response]:
    """Change literal overrides or compare the other origins in the prompt."""
    default = int(base["row"])
    focus = subject(book, tokenize(base["prompt"]).split(), text.case)
    canonical = matched = default
    if focus:
        words = tokenize(base["prompt"]).split()
        literal = " ".join(words[focus.start : focus.start + focus.width])
        canonical = focus.row
        if labels[canonical] == literal:
            matched = canonical
    plan = {
        "folded": canonical,
        "matched": matched,
        "context": choose(book, base, options),
    }
    memo = {default: base}
    for row in set(plan.values()) - {default}:
        memo[row] = replace(book, text, base, row)
    return {mode: memo[row] for mode, row in plan.items()}


def write(mode: str, rows: list[Response]) -> None:
    """Freeze predictions without using reference answers."""
    with (OUT / f"{mode}.tsv").open("w", encoding="utf-8") as output:
        writer = csv.DictWriter(
            output,
            fieldnames=list(rows[0]),
            delimiter="\t",
            quoting=csv.QUOTE_NONE,
            quotechar=None,
        )
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    """Freeze Atlas predictions and check where the answer could have occurred."""
    folder = OUT / "edge"
    book = Corpus(folder)
    text = Text(folder / "train.txt", book)
    baseline = read(folder / "atlas.tsv")
    options: dict[str, list[int]] = {r["subject"]: [] for r in baseline}
    for i, key in enumerate(book.names):
        if key and key in options:
            options[key].append(i)
    labels = selected(
        folder / "train.titles", {book.pages[key] for key in options if key}
    )
    variants: dict[str, list[Response]] = {}
    for base in baseline:
        choices = alternatives(book, text, base, options[base["subject"]], labels)
        for mode, item in choices.items():
            variants.setdefault(mode, []).append(item)
    for mode, predictions in variants.items():
        write(mode, predictions)
    for mode, predictions in variants.items():
        print(mode)
        evaluate(book, options, baseline, predictions)


def evaluate(
    book: Corpus,
    options: dict[str, list[int]],
    baseline: list[Response],
    rows: list[Response],
) -> None:
    """Locate all occurrences of the reference inside the possible leads."""
    trials = comparisons("atlas")
    print(dict(totals(trials, rows, "primary", paired=True)))
    coverage: Counter[str] = Counter()
    for trial, row, base in zip(trials, rows, baseline, strict=True):
        coverage["total"] += 1
        target = book.table.encode(trial.expected.split())
        group = options[row["subject"]]
        found = {i for i in group if contains(book.text(i), target)}
        coverage["subject"] += bool(group)
        coverage["ambiguous"] += len(group) > 1
        coverage["changed row"] += row["row"] != base["row"]
        coverage["any mention"] += bool(found)
        coverage["base mention"] += int(base["row"]) in found
        coverage["new mention"] += int(row["row"]) in found
        coverage["gained"] += row["primary"] == trial.expected != base["primary"]
        coverage["lost"] += base["primary"] == trial.expected != row["primary"]
    print(dict(coverage))


if __name__ == "__main__":
    main()
