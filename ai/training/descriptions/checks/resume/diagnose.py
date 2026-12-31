"""Trace a change of evidence and bound what a choice of re-reading times could do."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.checks.inventory import records, suffixes
from ai.training.descriptions.checks.ledger import read, read_pages
from ai.training.descriptions.checks.requests import location, verify
from ai.training.descriptions.checks.resume.path import direct, first, resume
from ai.training.descriptions.checks.resume.routes import bound, replans
from ai.training.descriptions.checks.score import publish
from ai.training.descriptions.write.encode import root

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence
    from pathlib import Path

    from ai.training.descriptions.checks.inventory import Found
    from ai.training.descriptions.checks.ledger import Answer, Page
    from ai.training.descriptions.checks.resume.path import Stop
    from ai.training.descriptions.checks.resume.routes import Route
    from ai.training.descriptions.checks.score import Row

type Counts = dict[str, Counter[str]]


def least(stops: Sequence[Stop]) -> list[int | None]:
    """Give a retrospective upper bound. Only already-correct words advance a cut."""
    costs: list[int | None] = [None] * len(stops)
    for i in reversed(range(len(stops))):
        stop = stops[i]
        if stop.exact():
            costs[i] = 0
        elif stop.through > i:
            reached = [n for n in costs[i + 1 : stop.through + 1] if n is not None]
            if reached:
                costs[i] = 1 + min(reached)
    return costs


def positions(
    source: Path, split: str, pages: Sequence[Page], *, raw: bool
) -> list[str]:
    """Classify each opening directly from the independent writer's evidence fields."""
    name = source / "breadth" / f"{split}.prefix.events.tsv"
    if name.resolve() not in verify(name.with_name(f"{split}.prefix.sha256")):
        raise ValueError("Unsealed evidence")
    out = []
    with name.open(encoding="ascii") as f:
        items = ((p.ordinal, k) for p in pages for k in p.cuts(partial=True))
        for expected, line in zip(items, f, strict=True):
            i, k, n, a, b, c, d, e, g = map(int, line.split())
            matched, suffix, moved = (a, b, c) if raw else (d, e, g)
            if (
                expected != (i, k)
                or max(matched, suffix, moved) > n
                or (matched and (suffix or moved))
            ):
                raise ValueError("Malformed support counts")
            out.append("start" if matched else "suffix" if suffix else "literal")
    return out


def reach(before: Stop, rolling: Stop, cost: int | None) -> dict[str, int]:
    """Compare the specified one-word iteration and the retrospective bound."""
    old = before.exact()
    new = rolling.exact()
    multiple = cost is not None and cost > 1
    if (old or new) and cost is None:
        raise ValueError("An actual completion must be reachable")
    return {
        "n": 1,
        "direct": int(old),
        "iterated": int(new),
        "gain": int(new and not old),
        "loss": int(old and not new),
        "possible": int(cost is not None),
        "one_revision": int(cost == 1),
        "several_necessary": int(multiple),
        "actual_several_necessary": int(multiple and new),
        "missed_by_both": int(cost is not None and not (old or new)),
    }


def changed(a: Answer, b: Answer, old: Stop, now: Stop) -> dict[str, int]:
    """Compare the ending prescribed earlier with a new request at the same place."""
    prior = a._replace(words=a.words[1:])
    return {
        "n": 1,
        "changed": int(prior != b),
        "next_changed": int(prior.first() != b.first()),
        "length_changed": int(len(prior.words) != len(b.words)),
        "direct": int(old.exact()),
        "revised": int(now.exact()),
        "gain": int(now.exact() and not old.exact()),
        "loss": int(old.exact() and not now.exact()),
    }


class Case(NamedTuple):
    """One independent opening at Start and every later cut."""

    page: Page
    answers: list[Answer]
    witnesses: list[Found]
    origins: list[str]
    control: Answer | None


@dataclass(slots=True)
class Diagnosis:
    """Keep computed bounds and observed changes in separate tables."""

    bounds: Counts = field(default_factory=lambda: defaultdict(Counter))
    transitions: Counts = field(default_factory=lambda: defaultdict(Counter))
    verified: int = 0

    def add(self, case: Case) -> None:
        """Follow every opening through the first disagreement."""
        p, answers, witnesses, support, control = case
        if not p.paired():
            return
        old = direct(p.label, answers)
        rolled = resume(old, 1)
        costs = least(old)
        if control is not None:
            if rolled[0][:2] != first(p.label, 0, control)[:2]:
                raise ValueError(("Replan changed", p.ordinal))
            self.verified += 1
        for k in range(len(p.label)):
            data = reach(old[k], rolled[k], costs[k])
            self.bounds["supplied" if k else "blank"].update(data)
            if not k:
                if witnesses[k].fresh():
                    self.bounds["new_blank"].update(data)
                continue
            self.bounds[support[k]].update(data)
            if witnesses[k].fresh() and k + 2 <= len(p.label):
                self.bounds["unseen_two_up"].update(data)
            if old[k].through > k:
                key = support[k] + "_to_" + support[k + 1]
                self.transitions[key].update(
                    changed(answers[k], answers[k + 1], old[k], old[k + 1])
                )


class Experiment:
    """Use only sealed responses, excluding Start from supplied-origin transitions."""

    def __init__(self, split: str, *, pilot: bool) -> None:
        """Align all response and exposure rows."""
        self.base = location(split, pilot=pilot)
        self.source = root(pilot=pilot)
        self.split = split
        self.pages = list(read_pages(split, pilot=pilot))
        self.full = records(self.base / f"{split}.truth.tsv", self.pages)
        self.tails = list(suffixes(self.base / f"{split}.truth.prefix.tsv", self.pages))
        self.checks = replans(self.source, split)
        self.origins = {
            k: positions(self.source, split, self.pages, raw=k) for k in (True, False)
        }

    def cases(self, route: Route) -> Iterator[Case]:
        """Present all cuts of one page while preserving missing sources."""
        a, b = route.paths(self.source, self.split)
        blank = read(a, self.pages)
        stream = read(b, self.pages, partial=True)
        control = (
            read(self.checks[route.name], self.pages)
            if route.name in self.checks
            else None
        )
        sites = iter(self.origins[route.later.endswith("_raw")])
        tails = iter(self.tails)
        for page, record, initial in zip(self.pages, self.full, blank, strict=True):
            replies = [initial, *(next(stream) for _ in page.label)]
            exposure = [record.whole, *(next(tails) for _ in page.label)]
            origins = ["blank", *(next(sites) for _ in page.label)]
            if not route.later.startswith("tail"):
                origins = ["literal" if s == "suffix" else s for s in origins]
            yield Case(
                page,
                replies,
                exposure,
                origins,
                next(control) if control is not None else None,
            )
        if next(stream, None) is not None or (
            control is not None and next(control, None) is not None
        ):
            raise ValueError("Unused replies")

    def run(self) -> None:
        """Publish the bound and transition counts after all controls agree."""
        out: list[Row] = []
        changes: list[Row] = []
        for route in bound(self.source, self.split):
            if route.name not in {
                "selected",
                "selected_raw",
            } and not route.name.startswith(("columns-parallel", "columns-serial")):
                continue
            stats = Diagnosis()
            for case in self.cases(route):
                stats.add(case)
            for key, row in sorted(stats.bounds.items()):
                out.append({"writer": route.name, "group": key, **row})
            for key, row in sorted(stats.transitions.items()):
                changes.append({"writer": route.name, "transition": key, **row})
            print(route.name, stats.verified, "independent replans checked", flush=True)
        folder = self.base / "resume"
        folder.mkdir(exist_ok=True)
        publish(folder / f"{self.split}.bounds.tsv", out)
        publish(folder / f"{self.split}.changes.tsv", changes)


if __name__ == "__main__":
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("split", choices=("dev", "test"))
    cmd.add_argument("--pilot", action="store_true")
    args = cmd.parse_args()
    Experiment(args.split, pilot=args.pilot).run()
