"""Try the combined procedures on a new sentence or replay the earlier requests."""

from __future__ import annotations

import argparse
import csv
from typing import TYPE_CHECKING

from ai.training.corpus.encyclopedia import tokenize
from ai.training.questions.interior import locations
from ai.training.questions.panel import HERE, eligible, fingerprint
from ai.training.questions.positions import Matrix
from ai.training.questions.revision import Revision
from ai.training.questions.score import directions, scores

if TYPE_CHECKING:
    from ai.training.questions.panel import Words


class Construct:
    """An exploratory combination chosen after the individual experiments."""

    def __init__(self, requests: list[Words]) -> None:
        """Fit no settings on the requests. Use them solely to select matrix entries."""
        self.rules = Revision()
        self.letters = self.rules.revisions["letters"]
        self.returning = self.rules.revisions["edges"]
        self.book = self.rules.book
        self.moving = self.book.mobile - self.book.ends - {self.book.add}
        self.positions = (
            Matrix(requests)
            if any(r[-1:] == ("?",) for r in requests)
            else Matrix([], train=False)
        )

    def ask(self, words: Words) -> Words:
        """Keep the earlier operation unless it moves the first of two enclosed words."""
        plain = self.letters.rewrite(words)
        body = words[:-1]
        ix = locations(body, self.book.mobile)
        if self.rules.signs.nested(body, ix):
            p = ix[0]
            if plain == (body[p], *body[:p], *body[p + 1 :], "?"):
                return self.rules.revisions["inside"].rewrite(words)
        return plain

    def change(self, words: Words) -> Words:
        """Keep spelling and pure position changes distinct."""
        if not eligible(words):
            return ()
        if words[-1] == ".":
            return self.ask(words)
        if words[0] in self.moving:
            return self.positions.restore(words, self.book, "peak")
        return self.returning.rewrite(words)

    def explain(self, words: Words) -> None:
        """Show how the following word and the two new adjacencies affect placement."""
        if words[-1:] != ("?",) or not eligible(words) or words[0] not in self.moving:
            return
        steps = self.positions.openings(words, self.book, "peak")
        for delta, after, minus_p in sorted(steps, reverse=True)[:3]:
            p = -minus_p
            print(
                f"  {words[p]} [{words[0]}] {words[p + 1]}   {float(delta):+.4f}   +1 fraction {float(after):.4f}"
            )


def replay() -> None:
    """Report exploratory performance separately from the blind test."""
    groups = {
        name: scores(name)
        for name in ("test", "changes", "challenge", "revision", "series", "fresh")
    }

    def row(text: str) -> Words:
        return tuple(text.casefold().split())

    compare = Construct([row(q.row["source"]) for g in groups.values() for q in g])
    with (HERE / "replay.tsv").open("w", encoding="utf-8", newline="") as file:
        out = csv.writer(file, delimiter="\t", lineterminator="\n")
        out.writerow(
            [
                "sample",
                "direction",
                "all",
                "agreed",
                "again",
                "combined",
                "gained",
                "lost",
                "both_decline",
                "false_offer",
            ]
        )
        for name, qs in groups.items():
            for direction, items in directions(qs):
                proposed = [compare.change(row(q.row["source"])) for q in items]
                effective = [
                    q.accepted and fingerprint(w) == q.a
                    for q, w in zip(items, proposed, strict=True)
                ]
                paired = list(zip(items, effective, strict=True))
                out.writerow(
                    [
                        name,
                        direction,
                        len(items),
                        sum(q.accepted for q in items),
                        sum(q.matches() for q in items),
                        sum(effective),
                        sum(ok and not q.matches() for q, ok in paired),
                        sum(q.matches() and not ok for q, ok in paired),
                        sum(q.rejected for q in items),
                        sum(
                            q.rejected and bool(w)
                            for q, w in zip(items, proposed, strict=True)
                        ),
                    ]
                )
                if name == "series" and direction == "tell":
                    for rule in ("lost", "gained", "peak"):
                        print(
                            "Exploratory",
                            rule,
                            sum(
                                fingerprint(
                                    compare.positions.restore(
                                        row(q.row["source"]), compare.book, rule
                                    )
                                )
                                == q.a
                                for q in items
                            ),
                        )


def main() -> None:
    """Read complete English forms and show the exact words generated."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sentences", nargs="*")
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    if args.replay:
        replay()
        return
    if not args.sentences:
        parser.error("Provide sentences or --replay")
    requests = [tuple(tokenize(s).casefold().split()) for s in args.sentences]
    writer = Construct(requests)
    for text, words in zip(args.sentences, requests, strict=True):
        print(text)
        writer.explain(words)
        print(" ".join(writer.change(words)) or "—")


if __name__ == "__main__":
    main()
