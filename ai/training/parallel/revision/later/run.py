"""Replay a fresh request under four wordings and with additional observations."""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.parallel.align import tokenize
from ai.training.parallel.revision.blocks import decide, examples, project, rank
from ai.training.parallel.revision.choose import decide as older
from ai.training.parallel.revision.choose import prompt, propose
from ai.training.parallel.revision.later.transcript import make, write
from ai.training.parallel.revision.panel import Case, Trial
from ai.training.parallel.revision.regroup import report
from ai.training.parallel.revision.signals import Collection, locate
from ai.training.parallel.revision.signals import propose as lexical

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Row
    from ai.training.parallel.revision.later.transcript import Labels


class Scenario(NamedTuple):
    """Markers and expected endings stay outside all inference functions."""

    name: str
    labels: Labels
    template: str
    one: Row
    two: Row

    def pair(self, *, new: bool) -> tuple[Case, Case]:
        """Vary one observed word and keep the records in the same order."""
        a, b = self.labels[2:] if new else self.labels[:2]
        return (
            Case(f"{self.name}/{b}", self.template.replace("~", b), self.two),
            Case(f"{self.name}/{a}", self.template.replace("~", a), self.one),
        )

    def audit(self) -> None:
        """Report any departure from the original instructions."""
        words = tokenize(self.template)
        if (
            self.template.count("~") != 1
            or not all(x.isalpha() for x in self.labels)
            or len(set(self.labels)) < 4
        ):
            print("Marker format", self.name)
        if [words.count(x) for x in self.labels] != [1, 1, 0, 0]:
            print("Marker counts", self.name)
        for case in self.pair(new=True):
            case.audit()


def scenarios() -> Iterator[Scenario]:
    """Read the scenarios without revising the authors' labels."""
    for path in sorted(Path(__file__).parent.glob("*.tsv")):
        for line in path.read_text(encoding="utf-8").splitlines():
            name, x, y, u, v, msg, yes, no = line.split("\t")
            yield Scenario(
                f"{path.stem}/{name}", (x, y, u, v), msg, tokenize(yes), tokenize(no)
            )


def supplemented(text: str, labels: Labels) -> dict[str, list[Row]]:
    """Vary the supplied wording evidence without consulting the intended ending."""
    one = make(labels, depth=1)
    two = make(labels, depth=2)
    return {
        "once": write(text, one, depth=1),
        "relabel": write(text, make(labels, depth=1, flip=True), depth=1),
        "absolute": write(text, one, depth=1, absolute=True),
        "early": write(text, one, depth=0),
        "remove": write(text, make(labels, depth=1, remove=True), depth=1),
        "reverse": write(text, make(labels, depth=1, reverse=True), depth=1),
        "two": write(text, two, depth=2),
        "two_flip": write(text, make(labels, depth=2, flip=True), depth=2),
        "two_early": write(text, two, depth=1),
        "two_absolute": write(text, two, depth=2, absolute=True),
    }


def run(case: Case, lexicon: Collection, extra: Labels | None, *, show: bool) -> Trial:
    """Keep every prediction separate from checking the reference ending."""
    items = examples(case.text)
    groups = decide(items)
    early = older(propose(*prompt(case.text), {}))
    for key in ("twice", "signed", "whole", "bag"):
        groups["old_" + key] = early[key]
    more, options = lexical(case.text, lexicon, trace=False)
    groups.update(more)
    if extra:
        groups.update(supplemented(case.text, extra))
    if show:
        print(case.name, case.text)
        print("expected", case.answer)
        for x in items:
            print(
                "source",
                x.ending,
                "proposal",
                project(x, separate=False),
                "rank",
                rank(x),
            )
        print("correct", [r for r, v in groups.items() if v == [case.answer]])
    return Trial(groups, case.answer, case.answer in options)


def identified(case: Case, labels: Labels) -> bool:
    """Check separately whether the signaled vocabulary was even found."""
    items = examples(case.text)
    high = max((rank(r)["whole"] for r in items), default=0)
    best = [r for r in items if rank(r)["whole"] == high]
    if len(best) != 2:
        return False
    clues = locate(*best)
    a, b, c, d = [s.lower() for s in labels]
    query_tokens = tokenize(case.text.lower())
    return any(
        {s.first, s.second} == {a, b} and s.new in {c, d} and s.new in query_tokens
        for s in clues
    )


def additional(pairs: list[tuple[Trial, Trial]]) -> None:
    """Report which direction changed and whether reversing the evidence mattered."""
    for method in ("whole", "bag", "letters", "flanks", "once", "reverse"):
        if method not in pairs[0][0].market:
            continue
        totals = [Fraction(), Fraction()]
        for pair in pairs:
            for i, q in enumerate(pair):
                answers = q.market[method]
                if q.need in answers:
                    totals[i] += Fraction(1, len(answers))
        print(method, "kept, changed", *totals)
    if "once" not in pairs[0][0].market:
        return
    tallies: Counter[str] = Counter()
    for x, y in pairs:
        for q, other in ((x, y), (y, x)):
            m = q.market
            tallies["flip"] += int(m["once"] == m["relabel"])
            tallies["equal after reverse"] += set(m["once"]) == set(m["reverse"])
            tallies["reverse other"] += m["reverse"] == [other.need]
            tallies["reverse changed"] += m["once"] == [q.need] and m["reverse"] == [
                other.need
            ]
    print("outcomes", dict(tallies))


def main() -> None:
    """Compare *pairs* of single-prompt trials, keeping both outcomes out of view."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", default="pg19", choices=("pg19", "tatoeba", "wiki"))
    parser.add_argument("--examples", action="store_true")
    args = parser.parse_args()
    material = list(scenarios())
    if len(material) != 32:
        raise ValueError("Expected four files of eight scenarios")
    for t in material:
        t.audit()
    print("distinct prior cues", len({frozenset(q.labels[:2]) for q in material}))
    print("distinct all cues", len({frozenset(q.labels) for q in material}))
    lexicon = Collection(ROOT / args.corpus / "index")
    for new in (False, True):
        pairs = []
        covered = complete = 0
        for t in material:
            a, b = t.pair(new=new)
            labels = t.labels if new else None
            result = (
                run(a, lexicon, labels, show=args.examples),
                run(b, lexicon, labels, show=args.examples),
            )
            pairs.append(result)
            if new:
                k = sum(identified(item, t.labels) for item in (a, b))
                covered += k
                complete += k == 2
                if args.examples:
                    print("identified", t.name, k)
        report("new" if new else "repeated", pairs)
        additional(pairs)
        if new:
            print("Located markers", covered, "pairs", complete)


if __name__ == "__main__":
    main()
