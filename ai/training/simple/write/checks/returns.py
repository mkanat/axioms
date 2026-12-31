"""Audit repeated opportunities on the already chosen transfers."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from itertools import groupby
from typing import TYPE_CHECKING

from ai.training.simple.write.checks.competition import DIR
from ai.training.simple.write.checks.effects import read
from ai.training.simple.write.checks.replay import (
    DATA,
    SPLITS,
    Align,
    Choices,
    load,
    rows,
)
from ai.training.simple.write.checks.report import Comparison, assess, digest, write

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.simple.write.checks.effects import Proposal
    from ai.training.simple.write.checks.replay import Claim, Key, Pair, Support, Words
    from ai.training.simple.write.checks.report import Result

RULES = ("all2", "rival2")


def width(prefix: Words, s: Words, u: int) -> tuple[int, int]:
    """Measure the winning suffix length and number of overlapping occurrences."""
    size = 0
    while size < min(u, len(prefix)) and prefix[-size - 1] == s[u - size - 1]:
        size += 1
    if not size:
        raise ValueError("Question without an aligned ending")
    ending = prefix[-size:]
    return size, sum(s[i - size : i] == ending for i in range(size, len(s) + 1))


def direction(last: tuple[int, int] | None, n: int, u: int) -> str:
    """Compare the signed movement since the previous alignment."""
    if last is None:
        return "direction_initial"
    before, at = last
    if u <= at:
        return "direction_nonpositive"
    if u - at < n - before:
        return "direction_slower"
    if u - at == n - before:
        return "direction_equal"
    return "direction_faster"


def earlier(previous: Claim, prefix: Words, source: Words) -> str:
    """Use only the already supplied continuation following the previous transfer."""
    if previous.cut + 2 > len(prefix):
        return "previous_unresolved"
    words = prefix[previous.cut : previous.cut + 2]
    moved = words == source[previous.d : previous.d + 2]
    stayed = words == source[previous.u : previous.u + 2]
    if moved and stayed:
        return "previous_both"
    if stayed:
        return "previous_copy"
    return "previous_move" if moved else "previous_other"


@dataclass(slots=True)
class History:
    """Keep earlier opportunities and earlier choices separate on a single page."""

    opportunity: set[Key] = field(default_factory=set)
    chosen: set[Key] = field(default_factory=set)
    origins: set[int] = field(default_factory=set)
    landings: set[int] = field(default_factory=set)
    starts: set[tuple[Key, int]] = field(default_factory=set)
    aligned: set[int] = field(default_factory=set)
    furthest: int = 0
    last: tuple[int, int] | None = None
    previous: Claim | None = None

    def step(self, n: int, u: int, options: dict[Key, int]) -> None:
        """Update with every aligned origin and every available option, including losers."""
        self.aligned.add(u)
        self.furthest = max(self.furthest, u)
        self.last = n, u
        self.opportunity.update(options)

    def add(self, key: Key, cl: Claim) -> None:
        """Commit a choice only after classifying its earlier evidence."""
        self.chosen.add(key)
        self.origins.add(cl.u)
        self.landings.add(cl.d)
        self.starts.add((key, cl.u))
        self.previous = cl

    def labels(
        self, key: Key, cl: Claim, prefix: Words, source: Words
    ) -> Iterator[str]:
        """Classify current movement before updating history."""
        yield "all"
        yield "first_key" if key not in self.chosen else "repeat_key"
        yield "first_eligible" if key not in self.opportunity else "repeat_eligible"
        yield "first_origin" if cl.u not in self.origins else "repeat_origin"
        yield "first_landing" if cl.d not in self.landings else "repeat_landing"
        if key in self.chosen:
            yield (
                "repeat_key_new_origin"
                if (key, cl.u) not in self.starts
                else "repeat_key_same_origin"
            )
        size, matches = width(prefix, source, cl.u)
        yield "one" if size == 1 else "longer"
        yield "unique" if matches == 1 else "ambiguous"
        yield direction(self.last, cl.cut, cl.u)
        checks = (
            "realigned_origin" if cl.u in self.aligned else "fresh_origin",
            "aligned_landing" if cl.d + 1 in self.aligned else "fresh_landing",
            "behind" if cl.d < self.furthest else "ahead",
        )
        yield from checks
        if self.previous is None:
            yield "first_page"
        else:
            yield "later"
            for check in checks:
                yield f"later_{check}"
            yield earlier(self.previous, prefix, source)


@dataclass(slots=True)
class Group:
    """Add per-page changes relative to the literal continuation."""

    comparison: Comparison = field(default_factory=Comparison)
    diff: Counter[int] = field(default_factory=Counter)

    def add(self, page: int, results: dict[str, Result]) -> None:
        """Apply a transfer to this subset only."""
        self.comparison.count(page, results)
        self.diff[page] += int(results["move"].two) - int(results["copy"].two)

    def export(self) -> dict[str, int]:
        """Keep complete page effects and gains or losses on individual questions."""
        totals = self.comparison.summarize()
        if totals["net_copy"] != self.diff.total():
            raise ValueError("Page and opening disagreement")
        return {
            "copy_up": sum(x > 0 for x in self.diff.values()),
            "copy_down": sum(x < 0 for x in self.diff.values()),
            **totals,
        }


class Questions:
    """Compare first exposure and repeat uses of a pair of edges."""

    def __init__(self, table: Support) -> None:
        """Find the most supported key once, from training."""
        self.lookup = Choices(table)
        self.largest = min(table, key=lambda k: (-table[k].positive, k), default=None)
        self.groups: dict[str, Group] = defaultdict(Group)

    def visit(self, pair: Pair, answers: dict[int, Claim], *, clean: bool) -> None:
        """Replay all earlier opportunities on each eligible article."""
        page, s, t = pair
        index = Align(s)
        log = History()
        for n, u in index.walk(t):
            options = dict(self.lookup.eligible(index, u))
            cl = answers.pop(n, None)
            if bool(options) != (cl is not None):
                raise ValueError("Missing or extra proposal")
            if cl is not None:
                key = s[u], s[cl.d - 1]
                if cl.u != u or cl.d != options[key] or cl.page != page:
                    raise ValueError("Misaligned proposal")
                labels = set(log.labels(key, cl, t[:n], s))
                known = cl.d - u in self.lookup.table[key].widths
                test = "known_width" if known else "unseen_width"
                labels.add(test)
                if "first_eligible" in labels:
                    labels.add(f"first_eligible_{test}")
                    if key != self.largest:
                        labels.add("first_eligible_without_largest")
                    if clean:
                        labels.add("first_eligible_clean")
                        if key != self.largest:
                            labels.add("first_eligible_clean_without_largest")
                if clean:
                    labels.add("clean")
                log.add(key, cl)
                now = assess(pair, cl)
                for group in labels:
                    self.groups[group].add(page, now)
            log.step(n, u, options)
        if answers:
            raise ValueError("Claims without matching cuts")

    def export(self, prior: dict[str, int]) -> dict[str, dict[str, int]]:
        """Check all-transfer totals against the earlier diagnostic before adding subsets."""
        full = self.groups["all"].export()
        for key, v in full.items():
            if v != prior[key]:
                raise ValueError(f"Accounting differs for {key}")
        for first, rest in (
            ("first_page", "later"),
            ("first_eligible", "repeat_eligible"),
            ("first_key", "repeat_key"),
            ("first_origin", "repeat_origin"),
            ("first_landing", "repeat_landing"),
            ("known_width", "unseen_width"),
        ):
            left = self.groups[first].comparison.total
            right = self.groups[rest].comparison.total
            if left + right != self.groups["all"].comparison.total:
                raise ValueError(f"Unbalanced partition at {first}")
        return {
            label: {
                "all_two": prior["all_two"],
                "literal": prior["literal"],
                "with_move": prior["literal"] + item.diff.total(),
                **item.export(),
            }
            for label, item in self.groups.items()
            if item.diff
        }


def tabulate(
    tables: dict[str, Support],
    data: Iterable[Pair],
    ledger: Iterable[Proposal],
    clean: set[int],
) -> dict[str, Questions]:
    """Read proposals in order and check both original rules on all pages."""
    groups = {k: Questions(table) for k, table in tables.items()}
    selected = (p for p in ledger if p.label in groups)
    page_records = groupby(selected, key=lambda p: p.claim.page)
    current = next(page_records, None)
    for pair in data:
        page = pair.page
        proposals: dict[str, dict[int, Claim]] = defaultdict(dict)
        if current is not None and current[0] == page:
            for item in current[1]:
                proposals[item.label][item.claim.cut] = item.claim
            current = next(page_records, None)
        for label, question in groups.items():
            question.visit(pair, proposals[label], clean=page in clean)
    if current is not None:
        raise ValueError("Unused positions")
    return groups


def standard(path: Path) -> dict[str, dict[str, int]]:
    """Recover the full earlier totals for this cohort."""
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        return {
            line["group"]: {k: int(v) for k, v in line.items() if k != "group"}
            for line in reader
        }


def main() -> None:
    """Use the already sealed questions for the requested split only."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SPLITS)
    parser.add_argument("--different", action="store_true")
    a = parser.parse_args()
    name = ("different-" if a.different else "") + a.split
    marked = (DATA / "different" if a.different else DATA) / f"{a.split}.clean"
    ledger = DIR / f"{name}.tsv"
    report = DIR / name
    summary = report / "summary.tsv"
    previous = standard(summary)
    marks = []
    for p in (ledger, *(DIR / f"{k}.json" for k in RULES)):
        value = digest(p)
        if (
            value
            != p.with_name(p.name + ".sha256").read_text(encoding="utf-8").split()[0]
        ):
            raise ValueError(f"Changed file {p}")
        marks.append(f"{value}  {p}")
    marks.extend(f"{digest(p)}  {p}" for p in (marked, summary))
    runs = tabulate(
        {k: load(DIR / f"{k}.json") for k in RULES},
        rows(a.split, different=a.different),
        read(ledger),
        set(map(int, marked.read_text(encoding="utf-8").splitlines())),
    )
    data = {}
    for label, q in runs.items():
        values = q.export(previous[label])
        data.update({f"{label}_{key}": v for key, v in values.items()})
        for subset in ("first_eligible", "repeat_eligible"):
            print(
                name,
                label,
                subset,
                *(
                    values.get(subset, {}).get(k, 0)
                    for k in ("available_two", "move_two", "copy_two", "net_copy")
                ),
            )
    write(report / "returns.tsv", data)
    (report / "returns_verified.txt").write_text(
        "\n".join(marks) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
