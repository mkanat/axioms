"""Evaluate whole endings and pairs of corrections on independently written prompts."""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.parallel.align import tokenize
from ai.training.parallel.compose import compose
from ai.training.parallel.revision.choose import RULES, decide, narrow, prompt, propose

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Row
    from ai.training.parallel.revision.choose import Frequencies

HERE = Path(__file__).parent
FAMILIES = ("exact", "wording", "story")


class Case(NamedTuple):
    """One exposed prompt and its separately held answer."""

    name: str
    text: str
    answer: Row

    def audit(self) -> None:
        """Report target visibility and repetition without dropping any item."""
        records, prefix = prompt(self.text)
        rows = [*records, prefix]
        absent = set(self.answer).difference(*rows)
        if absent:
            print("Absent tokens", self.name, sorted(absent))
        if any(
            row[i : i + len(self.answer)] == self.answer
            for row in rows
            for i in range(len(row))
        ):
            print("Exact earlier answer", self.name)
        target = tuple(x.lower() for x in self.answer if x.isalpha())
        for row in rows:
            labels = tuple(x.lower() for x in row if x.isalpha())
            if any(labels[i : i + len(target)] == target for i in range(len(labels))):
                print("Earlier words", self.name)
                return


def read(path: Path, *, old: bool = False) -> Iterator[tuple[Case, Case]]:
    """Pair by name and outcome, never by method or score."""
    pairs: dict[str, dict[str, Case]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if old:
            label, text, answer = line.split("\t")
            name, category = label.rsplit("_", 1)
            category = "kept" if category == "plain" else "changed"
        else:
            name, category, text, answer = line.split("\t")
        case = Case(f"{path.stem}/{name}/{category}", text, tokenize(answer))
        choices = pairs.setdefault(name, {})
        if category in choices:
            raise ValueError("Repeated condition")
        choices[category] = case
    for pair in pairs.values():
        if pair.keys() != {"kept", "changed"}:
            raise ValueError(f"Unexpected pair {pair}")
        yield pair["kept"], pair["changed"]


class Trial(NamedTuple):
    """Every rule's answer set and a bound under ideal example selection."""

    market: dict[str, list[Row]]
    need: Row
    available: bool


def evaluate(case: Case, evidence: Frequencies, *, examples: bool) -> Trial:
    """Only score once a system has committed to an ending."""
    records, prefix = prompt(case.text)
    offers = propose(records, prefix, evidence)
    choices = decide(offers)
    control = compose(records, prefix)
    if any(choices[r] != control[r] for r in ("links", "twice")):
        raise ValueError("Controls differ from the original implementation")
    if examples:
        print("\n", case.name, case.text, "expected", " ".join(case.answer))
        for o in offers:
            print(o.index, o.twice, o.first, o.second, o.rows, o.other)
        for method in ("twice", "signed", "whole", "whole_signed"):
            print(method, choices[method])
    return Trial(choices, case.answer, any(o.twice == case.answer for o in offers))


def summary(label: str, trials: list[tuple[Trial, Trial]]) -> None:
    """Give expected credit for ties and count only singletons on the pair score."""
    print("\n", label, len(trials), "pairs")
    print(
        "Offered by twice",
        sum(t.available for p in trials for t in p),
        "both",
        sum(a.available and b.available for a, b in trials),
    )
    print("rule, kept, changed, both unique, identical, alternate, unique")
    for rule in RULES:
        kept = changed = Fraction()
        both = identical = opposite = unique = 0
        for a, b in trials:
            u, v = a.market[rule], b.market[rule]
            if a.need in u:
                kept += Fraction(1, len(u))
            if b.need in v:
                changed += Fraction(1, len(v))
            identical += set(u) == set(v)
            both += int(u == [a.need] and v == [b.need])
            opposite += (u == [b.need]) + (v == [a.need])
            unique += (len(u) == 1) + (len(v) == 1)
        print(rule, kept, changed, both, identical, opposite, unique)


def report(*, examples: bool, frames: bool) -> None:
    """Report all six panels and the earlier failures separately."""
    evidence = narrow() if frames else {}
    results: list[tuple[Trial, Trial]] = []
    for family in FAMILIES:
        subset: list[tuple[Trial, Trial]] = []
        for version in ("a", "b"):
            path = HERE / f"{family}_{version}.tsv"
            tests = list(read(path))
            if len(tests) != 8:
                raise ValueError(f"Expected eight pairs for {path}")
            for a, b in tests:
                a.audit()
                b.audit()
                if prompt(a.text)[1] != prompt(b.text)[1]:
                    print("Different queries", a.name)
                if a.answer == b.answer:
                    print("Identical answers", a.name)
                subset.append(
                    (
                        evaluate(a, evidence, examples=examples),
                        evaluate(b, evidence, examples=examples),
                    )
                )
        summary(family, subset)
        results.extend(subset)
    summary("All", results)
    paired = Counter(
        tuple(
            a.market[r] == [a.need] and b.market[r] == [b.need]
            for r in ("twice", "signed", "whole")
        )
        for a, b in results
    )
    print("Unique successes of twice, signed, whole", dict(sorted(paired.items())))
    older = [
        (evaluate(a, evidence, examples=False), evaluate(b, evidence, examples=False))
        for panel in ("a", "c")
        for a, b in read(HERE.parent / f"novel_{panel}.tsv", old=True)
    ]
    summary("Original A+C", older)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--examples", action="store_true")
    parser.add_argument("--frames", action="store_true")
    options = parser.parse_args()
    report(examples=options.examples, frames=options.frames)
