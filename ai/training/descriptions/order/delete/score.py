"""Score sealed spelling and ordering decisions against one hidden removal per page."""

from __future__ import annotations

import argparse
from collections import Counter
from random import Random
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.order.delete.prepare import DIRECTORY, SEED
from ai.training.descriptions.order.delete.write import METHODS, STUDIES, read
from ai.training.descriptions.order.prepare import WORK
from ai.training.descriptions.order.ranking import RULES, answers
from ai.training.descriptions.order.write import data

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.descriptions.order.delete.write import Proposal
    from ai.training.descriptions.order.prepare import Order
    from ai.training.descriptions.order.ranking import Answer


class Case(NamedTuple):
    """Hold the actual hidden word and the old response when all words were supplied."""

    word: str
    prior: Answer
    given: Proposal
    local: bool
    licensed: bool

    def possible(self) -> bool:
        """Check support from signed transfer or literal fallback."""
        return bool(self.prior.seen) or self.licensed

    def success(self, rule: str) -> bool:
        """Check the first selected spelling."""
        return self.given.choices[rule].word == self.word


class Ordered:
    """Retrieve each completed request, with the prior response as an exact check."""

    def __init__(self, folder: Path, study: str) -> None:
        """Record each unique question exactly once."""
        with (
            (folder / f"{study}.orders").open(encoding="utf-8") as questions,
            (folder / f"{study}.ordered").open(encoding="utf-8") as responses,
        ):
            if next(responses).split() != ["count", "observed", *RULES]:
                raise ValueError("Order responses were produced by a different writer")
            self.rows = list(zip(questions, responses, strict=True))
        self.used = set[int]()

    def verify(self, item: Proposal, links: str, expected: str, missing: str) -> None:
        """Require the very same order answers whenever the inferred word was right."""
        for proposal, index in zip(
            item.choices.values(), map(int, links.split()), strict=True
        ):
            word = proposal.word
            if not word:
                if index != 0:
                    raise ValueError("Order given to a pass")
            elif all(w == word for w in item.known):
                if index != -1:
                    raise ValueError("Wrong assignment to a trivial request")
            else:
                if not 1 <= index <= len(self.rows):
                    raise ValueError("Missing order request")
                self.used.add(index)
                request, result = self.rows[index - 1]
                if request != item.request(word):
                    raise ValueError("Different completed multiset")
                if word == missing and result != expected:
                    raise ValueError("Prior order writer gave a different response")


def compare(item: Proposal, response: Answer, reference: str, draw: Random) -> Case:
    """Verify the omission and the displayed order against the original study."""
    raw, chosen, short = reference.split("\t")
    if int(raw) != response.ordinal or tuple(short.split()) != response.target:
        raise ValueError("Wrong omission reference")
    bag = list(response.bag)
    if chosen != draw.choice(sorted(set(bag))):
        raise ValueError("Wrong hidden draw")
    bag.remove(chosen)
    if tuple(bag) != item.known or item.request(chosen) != response.reconstructed():
        raise ValueError("Question exposes a different part of the row")
    prose = item.paragraph.split()
    licensed = {prose[i - 1] for i in item.licensed}
    if (item.observations == 0 and response.seen) or bool(item.licensed) != bool(
        item.choices["position"].evidence[0]
    ):
        raise ValueError("Inconsistent literal or transferred sources")
    return Case(chosen, response, item, chosen in prose, chosen in licensed)


def cases(study: str, folder: Path, original: Path) -> Iterator[Case]:
    """Read the previously saved decisions only after both writers have finished."""
    results = Ordered(folder, study)
    draw = Random(SEED)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    with (
        (folder / f"{data(study)}.gold").open(encoding="utf-8") as references,
        (original / f"{study}.open").open(encoding="utf-8") as previous,
        (folder / f"{study}.pointers").open(encoding="utf-8") as links,
    ):
        next(previous)
        for item, response, reference, baseline, pointers in zip(
            read(study, folder),
            answers(study, folder=original),
            references,
            previous,
            links,
            strict=True,
        ):
            case = compare(item, response, reference, draw)
            results.verify(item, pointers, baseline, case.word)
            yield case
    if len(results.used) != len(results.rows):
        raise ValueError("Unused order questions")


def subsets(x: Case, *, distinct: bool) -> Iterator[str]:
    """Apply exclusions only after all predictions have been made."""
    yield "all"
    if len(set(x.prior.bag)) != len(x.prior.bag):
        yield "repeated"
        yield "still_visible" if x.word in x.given.known else "other_repeat"
        return
    yield "distinct"
    yield f"distinct_{len(x.prior.bag)}"
    yield "distinct_" + x.prior.category()
    if distinct:
        yield "distinct_first"
    yield "distinct_in" if x.local else "distinct_out"
    yield "distinct_supported" if x.given.licensed else "distinct_unsupported"
    if not set(x.given.known).intersection(x.given.paragraph.split()):
        yield "distinct_no_origin"
    if not x.prior.seen:
        yield "distinct_new_in" if x.local else "distinct_new_out"
        if x.licensed:
            yield "distinct_new_licensed"
        if not x.given.observations:
            yield "distinct_no_template"
            if not set(x.given.known).intersection(x.given.paragraph.split()):
                yield "absent_no_origin"
            yield f"absent_origins_{min(x.given.choices['generic'].evidence[0], 2)}"


HEADER = (
    "available",
    "mass",
    "ties",
    "joint_first",
    "short_first",
    "different_mass",
    "signed_mass_gain",
    "signed_mass_loss",
    "signed_joint_gain",
    "signed_joint_loss",
    "combined_gain",
    "combined_loss",
    "generic_gain",
    "generic_loss",
)


class Group:
    """Measure missing-spelling and whole-order recovery on identical pages."""

    def __init__(self) -> None:
        """Use exact numerators except for shared credit among tied orders."""
        self.n = 0
        self.possible = 0
        self.known = 0
        self.totals: dict[str, Counter[str]] = {rule: Counter() for rule in METHODS}
        self.joint = dict.fromkeys(METHODS, 0.0)
        self.short = dict.fromkeys(METHODS, 0.0)

    def add(self, x: Case) -> None:
        """Count exact recoveries only for correct missing spellings."""
        self.n += 1
        self.possible += x.possible()
        self.known += x.prior.winners["joint"][0] == x.prior.truth
        signed = x.given.choices["position"].word
        signed_hit = signed == x.word
        joint = x.prior.winners["joint"][0] == x.prior.truth
        short = x.prior.winners["short"][0] == x.prior.truth
        if signed_hit and not x.possible():
            raise ValueError("No witness for a correct signed proposal")
        for method, decision in x.given.choices.items():
            hit = x.success(method)
            amount = self.totals[method]
            amount["available"] += bool(decision.word)
            amount["mass"] += hit
            amount["ties"] += decision.ties > 1
            amount["joint_first"] += hit and joint
            amount["short_first"] += hit and short
            amount["different_mass"] += decision.word != signed
            amount["signed_mass_gain"] += signed_hit and not hit
            amount["signed_mass_loss"] += hit and not signed_hit
            amount["signed_joint_gain"] += signed_hit and not hit and joint
            amount["signed_joint_loss"] += hit and not signed_hit and joint
            for method_key in ("combined", "generic"):
                better = x.success(method_key)
                amount[method_key + "_gain"] += better and not hit and joint
                amount[method_key + "_loss"] += hit and not better and joint
            self.joint[method] += x.prior.credit("joint") if hit else 0
            self.short[method] += x.prior.credit("short") if hit else 0

    def rows(self, key: str) -> Iterator[tuple[str | int, ...]]:
        """Record exact numerator totals and shared order credits."""
        for rule in METHODS:
            yield (
                key,
                rule,
                self.n,
                self.possible,
                self.known,
                *(self.totals[rule][field] for field in HEADER),
                f"{self.joint[rule]:.9f}",
                f"{self.short[rule]:.9f}",
            )


def score(study: str, folder: Path = DIRECTORY, original: Path = WORK) -> None:
    """Evaluate the original and inferred requests with the same order reader."""
    groups: dict[str, Group] = {}
    seen: set[Order] = set()
    for record in cases(study, folder, original):
        for key in subsets(record, distinct=record.given.known not in seen):
            if key not in groups:
                groups[key] = Group()
            groups[key].add(record)
        if len(set(record.prior.bag)) == len(record.prior.bag):
            seen.add(record.given.known)
    with (folder / f"{study}.score.tsv").open("w", encoding="utf-8") as stream:
        print(
            "group",
            "method",
            "n",
            "signed_possible",
            "all_given_joint_first",
            *HEADER,
            "joint_shared",
            "short_shared",
            sep="\t",
            file=stream,
        )
        for group in sorted(groups):
            for row in groups[group].rows(group):
                print(*row, sep="\t", file=stream)
                if group in {"distinct", "distinct_new"} and row[1] in {
                    "position",
                    "presence",
                    "mirror",
                    "unsigned",
                    "backoff",
                }:
                    print(*row)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", choices=STUDIES)
    score(parser.parse_args().study)
