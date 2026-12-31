"""Check whether spelling evidence can also identify mistaken insertions."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple, override

from ai.training.corpus.encyclopedia import tokenize
from ai.training.questions.challenge import Challenge
from ai.training.questions.conditions import Restrictions
from ai.training.questions.confirm import excluded
from ai.training.questions.discover import MIN_MOVE, PREFIX, rows
from ai.training.questions.families import Family, read
from ai.training.questions.family import fold
from ai.training.questions.insert_score import previous_groups
from ai.training.questions.insertions import Revisit, discover, site
from ai.training.questions.panel import (
    HERE,
    WORK,
    Item,
    eligible,
    evaluate,
    pool,
    priority,
)
from ai.training.questions.run import realign
from ai.training.questions.study import predict

if TYPE_CHECKING:
    from ai.training.questions.insertions import Insertions
    from ai.training.questions.panel import Words
    from ai.training.questions.run import Observations

type Rules = dict[str, set[str]]


class Evidence(NamedTuple):
    """Witness counts for one Mass in three different roles."""

    heads: int
    questions: int
    statements: int
    moved: int
    changed: int

    @property
    def supported(self) -> bool:
        """Allow a second source of evidence for sparse alignments."""
        return self.heads >= MIN_MOVE or self.statements >= MIN_MOVE

    @property
    def preferred(self) -> bool:
        """Require more insertion witnesses in questions than competing changes."""
        return self.questions > self.moved + self.changed

    def part(self) -> str:
        """Name groups using only observations from training."""
        if self.heads >= MIN_MOVE:
            return "broad"
        if self.heads == 2:
            return "two"
        return "one-in" if self.preferred and self.supported else "one-out"


def statements(book: Observations, targets: set[str]) -> Counter[str]:
    """Count A Z B and A B after the same learned opening in statements."""
    seen = {
        seq
        for seq, _ in rows(".", "full")
        if any(seq[:i] in book.openings for i in range(1, min(PREFIX + 1, len(seq))))
    }
    return Counter(
        seq[i]
        for seq in seen
        for i in range(1, min(PREFIX + 1, len(seq) - 1))
        if seq[i] in targets
        and seq[:i] in book.openings
        and seq[:i] + seq[i + 1 :] in seen
    )


def compare(initial: Challenge, markers: Insertions) -> dict[str, Evidence]:
    """Check whether a possible insertion was a mover or a changed spelling."""
    book = initial.book
    direct = markers.observations
    targets = set(direct) - {markers.openings.evidence.x}
    other_end = statements(book, targets)
    retained = set(initial.checked.match.values()) | set(
        initial.checked.inverse.values()
    )
    changes = book.changes + realign(book, "again")
    edits = Counter[str]()
    for e in retained:
        edits[e.x] += changes[e]
        edits[e.y] += changes[e]
    discovered = {
        t: Evidence(
            len(direct[t]),
            direct[t].total(),
            other_end[t],
            book.moves[t] if t in book.mobile else 0,
            edits[t],
        )
        for t in sorted(targets)
    }
    with (HERE / "evidence.tsv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(("word", *Evidence._fields))
        writer.writerows((t, *v) for t, v in discovered.items())
    return discovered


def rules(broad: set[str], repeated: set[str], data: dict[str, Evidence]) -> Rules:
    """Separate confirmation by an additional End from conflicts with other roles."""
    supported = {t for t, e in data.items() if e.supported}
    preferred = {t for t, e in data.items() if e.preferred}
    return {
        "repeated": repeated,
        "broad": broad,
        "guard_broad": broad & preferred,
        "all": set(data),
        "supported": supported,
        "preferred": preferred,
        "no_moves": {t for t in supported if data[t].questions > data[t].changed},
        "no_changes": {t for t in supported if data[t].questions > data[t].moved},
        "exclusive": {t for t in supported if not data[t].changed + data[t].moved},
        "combined": supported & preferred,
    }


def draw(book: Observations, data: dict[str, Evidence]) -> list[Item]:
    """Take all eligible new questions and stratify the more numerous statements."""
    before = previous_groups() | excluded(("insert",))
    candidates = set(data)
    selected: list[Item] = []
    for direction, sample in pool("dev").items():
        groups: dict[str, list[Item]] = defaultdict(list)
        for q in sample:
            s = fold(q.text)
            if q.group in before or (
                direction == "tell" and s[0] not in book.ends | {book.add}
            ):
                continue
            i = site(s, book, candidates)
            if i:
                groups[data[s[i]].part()].append(q)
            elif direction == "tell" and site(s, book, None):
                groups["other"].append(q)
        for label, items in sorted(groups.items()):
            n = 280 if direction == "ask" else (60 if label == "other" else len(items))
            print(direction, label, len(items), "sample", n)
            if len(items) < n:
                raise ValueError("Unexpected eligible count")
            selected.extend(
                sorted(items, key=lambda q: priority("support/" + q.uid))[:n]
            )
    if len(selected) != 2240 or len({q.group for q in selected}) != len(selected):
        raise ValueError("Unexpected sample size or repeated prompts")
    return sorted(selected, key=lambda q: priority("support/sheet/" + q.uid))


class Competing(Revisit):
    """Change only which words can be temporarily set aside."""

    def __init__(
        self,
        items: list[Item],
        markers: Insertions,
        tests: Restrictions,
        choices: Rules,
    ) -> None:
        """Retain one complete writer and supply each inventory in turn."""
        super().__init__(items, markers, tests)
        self.choices = choices

    @override
    def outputs(self, words: Words) -> dict[str, Words]:
        """Use no test answers or other requests to control any insertion."""
        s = fold(words)
        answer = self.base(s)
        outputs = {"earlier": answer}
        outputs.update(
            (name, self.restore(s, answer, allowed))
            for name, allowed in self.choices.items()
        )
        return {
            name: self.tests.choices(s, x, self.exchange(s, x))["realigned"]
            for name, x in outputs.items()
        }


def main() -> None:
    """Regenerate the experiment or try the combined evidence on supplied sentences."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true")
    parser.add_argument("sentences", nargs="*")
    args = parser.parse_args()
    initial = Challenge()
    book = initial.book
    tests = Restrictions(Family(read(), book.usage))
    markers = discover(book, tests)
    data = compare(initial, markers)
    choices = rules(markers.broad, markers.repeated, data)
    print("Candidates", {name: len(terms) for name, terms in choices.items()})
    if args.sentences:
        examples = [
            Item(str(i), tuple(tokenize(t).split()), "", "")
            for i, t in enumerate(args.sentences)
        ]
        writer = Competing(examples, markers, tests, choices)
        for q in examples:
            print(" ".join(q.text))
            if not eligible(q.text):
                print("—")
                continue
            for name, output in writer.outputs(q.text).items():
                if name in {"earlier", "broad", "combined"}:
                    print(name, " ".join(output) or "—")
        return
    items = draw(book, data)
    if not args.collect:
        predict(
            items, Competing(items, markers, tests, choices), WORK / "full-support.tsv"
        )
    evaluate("support", items, collect=args.collect, blind_ids=True)


if __name__ == "__main__":
    main()
