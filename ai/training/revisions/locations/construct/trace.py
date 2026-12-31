"""Replay selected development leads and explain their exact interval evidence."""

from __future__ import annotations

import argparse
from contextlib import ExitStack
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.revisions.pairs import pairs
from ai.training.revisions.locations.construct import prepare, records, write
from ai.training.revisions.locations.construct.observations import ask, grade, issue

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.corpus.revisions.pairs import Pair
    from ai.training.revisions.locations.construct.paths import Text


class Passage(NamedTuple):
    """Answers and labels for one replay, with the original local numbering."""

    pair: Pair
    old: Text
    visible: Text
    full: Text
    names: dict[int, str]
    reply: write.Forecast

    def show(self, row: Text) -> str:
        """Decode a sequence of local IDs."""
        return " ".join(self.names[i] for i in row)

    def display(self, withdrawals: set[int]) -> None:
        """Show the three distinct ways to use the same observed Masses."""
        choices = self.reply.choices()
        first = choices["primary"]
        kept = tuple((gap, body) for gap, body in first if gap not in withdrawals)
        print("Page", self.pair.page, self.pair.revision_url)
        print("Earlier       ", self.pair.old)
        print("Visible       ", self.show(self.visible))
        print("First path    ", self.show(write.construct(self.visible, first)))
        print(
            "All agree     ",
            self.show(write.construct(self.visible, choices["all_agree"])),
        )
        print("After training", self.show(write.construct(self.visible, kept)))
        print("Reference     ", self.show(self.full))
        print("Required counts", *self.reply.required)
        print("Optional counts", *self.reply.optional)

    def explain(
        self,
        decisions: str,
        questions: Iterator[str],
        evidence: Iterator[str],
    ) -> None:
        """Verify all decisions and display the evidence behind the original rule."""
        choices = self.reply.choices()
        first = choices["primary"]
        history = list(issue.histories(first, evidence))
        rejected = issue.read(decisions)
        replayed = issue.decide(choices, iter(history))
        if [set(group) for group in replayed] != list(rejected.values()):
            raise ValueError("The saved withdrawals failed to replay")
        self.display(rejected["veto"])
        query = iter(ask.queries(self.pair.old.split(), self.old, self.visible, first))
        for (gap, body), event in zip(first, history, strict=True):
            if len(body) > ask.WIDTH:
                print("Gap", gap, "too long for lookup", self.show(body))
                continue
            line = next(query)
            if next(questions).removesuffix("\n") != line:
                raise ValueError("Unexpected training question")
            _, _, a, span, b, _ = line.split("\t")
            label = "withdraw" if gap in rejected["veto"] else "keep"
            row = event.near
            print("Gap", gap, label, a, "[", span, "]", b)
            print("   Eligible", row.n, "retained", row.stay, "contracted", row.lost)
            if row.lost:
                print("   First contraction on training page", row.lost_page)
        print()


def replay(pair: Pair, question: str, key: str, reply: write.Forecast) -> Passage:
    """Verify the saved output, addresses and tokenization before printing the labels."""
    x, y = write.inputs(question)
    if write.predict(x, y) != reply:
        raise ValueError("Replaying the original question gave different predictions")
    previous = pair.old.split()
    words = pair.new.split()
    page, rev, i, j, *hidden = map(int, key.split())
    if (page, rev, i, j) != pair[:4]:
        raise ValueError("Wrong original page")
    old, visible, full, _ = records.identify(previous, words, tuple(hidden))
    if (old, visible) != (x, y):
        raise ValueError("The supplied arrays differ from the two observations")
    names = dict(zip(x, previous, strict=True))
    names.update(zip(full, words, strict=True))
    return Passage(pair, x, y, full, names, reply)


def report(requested: set[int]) -> None:
    """Read each precomputed stream once, without opening any test files."""
    work = grade.BASE / "dev"
    lead = prepare.base("dev", "occurrences")
    unresolved = requested.copy()
    with ExitStack() as stack:
        questions = stack.enter_context((work / "questions").open(encoding="utf-8"))
        evidence = stack.enter_context((work / "evidence").open(encoding="ascii"))
        plans = stack.enter_context((work / "decisions").open(encoding="ascii"))
        raw = [
            stack.enter_context((lead / name).open(encoding="ascii"))
            for name in ("requests", "key", "answers")
        ]
        for pair, lines in zip(pairs("dev"), zip(*raw, strict=True), strict=True):
            question, key, result = lines
            reply = write.read(result)
            plan = next(plans)
            if pair.page in unresolved:
                replay(pair, question, key, reply).explain(plan, questions, evidence)
                unresolved.remove(pair.page)
                if not unresolved:
                    return
            else:
                for _ in ask.eligible(reply.choices()["primary"]):
                    next(questions)
                    next(evidence)
    raise ValueError(
        f"Requested pages outside the development corpus: {sorted(unresolved)}"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("page", nargs="+", type=int)
    report(set(parser.parse_args().page))
