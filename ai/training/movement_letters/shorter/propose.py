"""Ask for a question from the unspaced letters, including shortened movers."""

from __future__ import annotations

import argparse
import csv
from typing import TYPE_CHECKING

from ai.training.movement_letters.cuts import Rule
from ai.training.movement_letters.motions import WORK as MAIN
from ai.training.movement_letters.panels import PANELS, items, project
from ai.training.movement_letters.shorter.discover import WORK
from ai.training.movement_letters.shorter.draw import choose
from ai.training.movement_letters.shorter.matrix import PROCEDURES, Matrix
from ai.training.movement_letters.write import divide_letters
from ai.training.questions.run import Observations, Transfer

if TYPE_CHECKING:
    from ai.training.questions.panel import Item, Words

NEW = "short"
SAMPLES = (*PANELS, NEW)


def requests(panel: str) -> dict[str, Item]:
    """Supply one statement per request, without reading any answer digests."""
    if panel == NEW:
        return {q.uid: q for q, _, _ in choose()}
    return {uid: q for uid, q in items(panel).items() if q.text[-1] == "."}


class Writer:
    """Use the earlier procedure on inputs without an accepted shorter form."""

    def __init__(self) -> None:
        """Keep observations for the supplied-space comparison separate."""
        self.book = Matrix.load()
        self.rule = Rule.load("nested")
        self.old = Transfer(
            Observations("nested", folder=MAIN / "nested"), extra="again"
        )
        self.given = Transfer(
            Observations("given", folder=MAIN / "given"), extra="again"
        )

    def answers(self, row: Words) -> dict[str, Words]:
        """Read only the unspaced input as divided by the letter aligner."""
        old = self.old.rewrite((*self.rule.apply(row), "."))
        results = {"nested": old}
        for method in PROCEDURES:
            results[method] = self.book.answer(row, method, question=True) or old
        item = self.book.find(row)
        recut = old
        if item and self.book.candidate(row, item):
            recut = self.old.rewrite((item.body, *item.rest, "."))
        results["cuts"] = recut
        results["kept"] = self.book.answer(row, "guard", question=True) or recut
        return results

    def predict(self, panel: str) -> None:
        """Save every answer in order separately from the reference collection."""
        inputs = requests(panel)
        supplied = {uid: project(q.text) for uid, q in inputs.items()}
        inferred = divide_letters(["".join(t) for t in supplied.values()])
        with (WORK / f"{panel}.tsv").open("w", encoding="ascii") as dst:
            output = csv.writer(dst, delimiter="\t", lineterminator="\n")
            for i, (uid, question) in enumerate(zip(inputs, inferred, strict=True)):
                proposals = self.answers(question.row)
                given = supplied[uid]
                proposals["given"] = self.given.rewrite(given)
                proposals["given_guard"] = (
                    self.book.answer(given[:-1], "guard", question=True)
                    or proposals["given"]
                )
                if not i:
                    output.writerow(("uid", "source", *proposals))
                output.writerow(
                    (
                        uid,
                        " ".join(question.row),
                        *(" ".join(x) for x in proposals.values()),
                    )
                )

    def demonstrate(self, prompts: list[str]) -> None:
        """Print the cut, alternatives and new question without source spaces."""
        for item in divide_letters(prompts):
            if item.end != ".":
                raise ValueError("Use a statement ending with a period")
            row = item.row
            proposals = self.answers(row)
            print("Input", " ".join(row))
            reading = self.book.find(row)
            if reading and self.book.candidate(row, reading):
                print("Observed alternatives", self.book.pool[reading.x])
            for name in ("nested", "pool", "matrix", "guard"):
                print(name, " ".join(proposals[name]) or "—")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--panels", choices=SAMPLES, nargs="+")
    group.add_argument("--prompts", nargs="+")
    args = parser.parse_args()
    writer = Writer()
    if args.prompts:
        writer.demonstrate(args.prompts)
    else:
        for name in args.panels:
            writer.predict(name)
