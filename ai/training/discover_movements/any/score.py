"""Match two blind judgments per change to their separate selection procedures."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.tatoeba import words
from ai.training.discover_movements.any.review import RULES, VOTES, study
from ai.training.discover_movements.any.transfer import known_rows
from ai.training.discover_movements.concordance import distant

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.discover_movements.any.review import Trial

type Grades = dict[str, tuple[str, str]]


def recover(items: Sequence[Trial]) -> Grades:
    """Require exactly two votes for each unique revision shown to readers."""
    needed = {r.uid() for x in items for r in x.variants.values()}
    grades = {}
    for line in VOTES.read_text(encoding="utf-8").splitlines():
        uid, a, b = line.split()
        needed.remove(uid)
        grades[uid] = (a, b)
    if needed:
        raise ValueError("Missing votes")
    return grades


class Rating(NamedTuple):
    """Use separate judgments for expression, question and change of Meaning."""

    votes: tuple[str, str]

    def usable(self) -> bool:
        """Count a grammatical result under both judgments."""
        return set(self.votes) <= {"M", "Q", "D"}

    def relation(self) -> bool:
        """Require agreement on the same specific kind of relationship."""
        return self.votes in {("M", "M"), ("Q", "Q")}


def summary(name: str, mode: str, entries: Sequence[Trial], grades: Grades) -> None:
    """Give each input in the group the same weight."""
    counts = Counter()
    for t in entries:
        mark = Rating(grades[t.variants[mode].uid()])
        counts["usable"] += mark.usable()
        counts["same"] += mark.votes == ("M", "M")
        counts["question"] += mark.votes == ("Q", "Q")
        counts["relationship"] += mark.relation()
        counts["different"] += mark.votes == ("D", "D")
        counts["bad_source"] += "B" in mark.votes
        proposal = Rating(grades[t.variants["movement"].uid()])
        if mode != "movement":
            counts["win"] += proposal.relation() > mark.relation()
            counts["loss"] += proposal.relation() < mark.relation()
    print(name, mode, len(entries), dict(counts))


def paired(items: Sequence[Trial], grades: Grades) -> None:
    """Compare strong and weak examples of precisely the same movement."""
    strong = [t for t in items if t.panel == "high"]
    weak = [t for t in items if t.panel == "low"]
    outcomes = Counter()
    rule = Counter()
    for u, v in zip(strong, weak, strict=True):
        a, b = u.variants["movement"], v.variants["movement"]
        if a.move.order != b.move.order:
            raise ValueError("Mismatched movements")
        rule[a.move.order.show()] += 1
        first = Rating(grades[a.uid()])
        second = Rating(grades[b.uid()])
        outcomes[(first.relation(), second.relation())] += 1
    print("matched", len(strong), outcomes, rule)


def novelty(items: Sequence[Trial], votes: Grades) -> None:
    """Verify independent transfer for each ordinary chosen answer."""
    known = known_rows()
    versions = [z.variants["movement"] for z in items if z.panel == "ordinary"]
    remote = distant(row for z in versions for row in z.move.rows())
    matched = Counter()
    for reading in versions:
        a, b = reading.move.rows()
        if words(" ".join(a)) in known:
            raise ValueError("Repeated primary source")
        matched["old answer"] += words(" ".join(b)) in known
        matched["both distant"] += a in remote and b in remote
        matched["related distant"] += (
            a in remote and b in remote and Rating(votes[reading.uid()]).relation()
        )
    print("novelty", matched)


def show(items: Sequence[Trial], votes: Grades) -> None:
    """Report every decision by digest and provenance without copying the sources."""
    count = Counter()
    for t in items:
        info = t.original
        reading = t.variants["movement"]
        label = votes[reading.uid()]
        if t.panel == "ordinary":
            count[(reading.move.order.show(), Rating(label).relation())] += 1
        print(
            t.panel,
            info.origin,
            info.doc,
            info.row,
            info.proposal.total,
            info.proposal.blank,
            reading.move.order.show(),
            *(
                f"{k}/{q.uid()}/{''.join(votes[q.uid()])}"
                for k, q in t.variants.items()
            ),
            sep="\t",
        )
    print("by movement", count)


def report(items: Sequence[Trial]) -> None:
    """Separate all prespecified comparisons including deliberate mismatches."""
    grades = recover(items)
    print(
        "read",
        len(grades),
        sum(a == b for a, b in grades.values()),
        Counter(grades.values()),
    )
    show(items, grades)
    for name in sorted({c for t in items for c in t.categories()}):
        subset = [t for t in items if name in t.categories()]
        for method in RULES:
            if method in subset[0].variants:
                summary(name, method, subset, grades)
    paired(items, grades)
    novelty(items, grades)


if __name__ == "__main__":
    report(study("train"))
