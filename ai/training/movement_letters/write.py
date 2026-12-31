"""Move Masses in unspaced questions or statements, preserving the new cuts."""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.movement_letters.cuts import METHODS, Rule
from ai.training.movement_letters.motions import LETTERS, WORK, unique
from ai.training.movement_letters.panels import PANELS, items, project
from ai.training.questions.run import Observations, Transfer, strongest
from ai.training.wordspaces.stream import divide

if TYPE_CHECKING:
    from ai.training.questions.panel import Words


class Query(NamedTuple):
    """The inferred units and final punctuation available to one writer."""

    row: Words
    end: str

    def under(self, rule: Rule) -> Words:
        """Take only the revised units and the final mark to the movement step."""
        return (*rule.apply(self.row), self.end)


def divide_letters(texts: list[str]) -> list[Query]:
    """Apply the frozen Tatoeba letter counts to each unspaced input."""
    with TemporaryDirectory(dir=WORK) as temp:
        raw = Path(temp) / "letters"
        target = Path(temp) / "divided"
        with raw.open("w", encoding="ascii") as data:
            for text in texts:
                body = text[:-1]
                if (
                    not body.isascii()
                    or not body.isalpha()
                    or not body.islower()
                    or text[-1] not in {".", "?"}
                ):
                    raise ValueError("Use lowercase ASCII letters with one final mark")
                print(body, file=data)
        divide(LETTERS, raw, target)
        results = target.read_text(encoding="ascii").splitlines()
    queries = []
    for text, row in zip(texts, results, strict=True):
        pieces = tuple(row.split())
        if "".join(pieces) != text[:-1]:
            raise ValueError("Unexpected change during division")
        queries.append(Query(pieces, text[-1]))
    return queries


def rotate(q: Query, pairs: Counter[tuple[str, str]]) -> Words:
    """Swap the longest opening directly observed trading places, ignoring spaces."""
    text = "".join(q.row)
    options = []
    for (a, h), n in pairs.items():
        old, new = (a + h, h + a) if q.end == "." else (h + a, a + h)
        if text.startswith(old) and len(text) > len(old):
            options.append((-len(old), -n, new + text[len(old) :]))
    if not options:
        return ()
    return (min(options)[-1], "?" if q.end == "." else ".")


def compare(
    method: str,
    inferred: dict[str, Query],
    given: dict[str, Words],
    outputs: dict[str, dict[str, Words]],
) -> None:
    """Keep the query and the supporting rows fixed in a given comparison."""
    book = Observations(method, folder=WORK / method)
    writer = Transfer(book, extra="again")
    first = Transfer(book)
    rule = Rule.load(method)
    revised = Rule.load("extend")
    for uid, q in inferred.items():
        source = given[uid] if method == "given" else q.under(rule)
        result = outputs[uid]
        answer = writer.rewrite(source)
        result[method] = answer
        if method == "inferred":
            result["input"] = writer.rewrite(q.under(revised))
            result["output"] = revised.apply(answer)
        if method == "extend":
            result["train"] = writer.rewrite((*q.row, q.end))
            result["plain"] = first.rewrite(source)
            result["literal"] = first.rewrite(source, "literal")
            result["swap"] = first.rewrite(source, "swap")
            result["move"] = first.rewrite(source, "move")
    if method == "inferred":
        book.add = strongest(
            Counter({h: n for h, n in book.adds.items() if h in book.mobile})
        )
        for uid, q in inferred.items():
            outputs[uid]["added"] = writer.rewrite((*q.row, q.end))
            outputs[uid]["added_input"] = writer.rewrite(q.under(revised))


def predict(panel: str) -> None:
    """Separate controls changing the input, the output and training itself."""
    requests = items(panel)
    given = {uid: project(q.text) for uid, q in requests.items()}
    raw = ["".join(tokens) for tokens in given.values()]
    inferred = dict(zip(requests, divide_letters(raw), strict=True))
    pairs = Counter((r.opening, r.head) for r in unique())
    outputs: dict[str, dict[str, Words]] = {
        uid: {"raw": rotate(q, pairs)} for uid, q in inferred.items()
    }
    revised = Rule.load("extend")
    for method in METHODS:
        compare(method, inferred, given, outputs)
    with (WORK / f"{panel}.tsv").open("w", encoding="ascii") as out:
        first_output = next(iter(outputs.values()))
        records = csv.writer(out, delimiter="\t", lineterminator="\n")
        records.writerow(["uid", "source", "revised", *first_output])
        for uid, q in inferred.items():
            records.writerow(
                [
                    uid,
                    " ".join((*q.row, q.end)),
                    " ".join(q.under(revised)),
                    *(" ".join(x) for x in outputs[uid].values()),
                ]
            )


def demonstrate(raw: list[str]) -> None:
    """Show the units before and after movement-based revisions."""
    queries = divide_letters([s.lower() for s in raw])
    for method in ("inferred", "turn", "extend", "nested"):
        rule = Rule.load(method)
        writer = Transfer(Observations(method, folder=WORK / method), extra="again")
        for q in queries:
            source = q.under(rule)
            print(
                method, " ".join(source), "->", " ".join(writer.rewrite(source)) or "—"
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    operation = parser.add_mutually_exclusive_group(required=True)
    operation.add_argument("--panels", nargs="+", choices=PANELS)
    operation.add_argument("--prompts", nargs="+")
    args = parser.parse_args()
    if args.prompts:
        demonstrate(args.prompts)
    else:
        for sample in args.panels:
            predict(sample)
