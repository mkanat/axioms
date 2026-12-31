"""Open the reference forms only after writing the expansion and following Mass."""

from __future__ import annotations

import argparse
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.initials.expand.align import Groups
from ai.training.initials.expand.context import INITIALS, examples
from ai.training.initials.expand.continuation import Inherited, Support, best, observed
from ai.training.initials.expand.write import answers, tag

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.initials.expand.context import Example
    from ai.training.initials.expand.write import Answer

EXPAND = (
    "common",
    "literal",
    "signed",
    "reverse",
    "near",
    "passage",
    "align",
    "phrase",
    "exclusive",
    "separate",
    "rotate",
    "omit",
    "volume",
    "position",
    "confirmed",
)
NEXT = (
    "raw",
    "plain",
    "after",
    "after_common",
    "after_chosen",
    "pool",
    "frequent",
    "chosen",
    "mirror",
    "displace",
    "definitions",
    "tie_pool",
    "tie_common",
    "tie_chosen",
    *(
        f"{k}_{v}"
        for k in ("full", "closer", "ties")
        for v in ("all", "top", "read", "mixed", "matched", "both")
    ),
)


class Trial(NamedTuple):
    """Keep coverage facts with each article and held-out occurrence."""

    case: Example
    guess: Answer
    reachable: bool
    repeat: bool
    upper: str | None
    alternative: str

    def form(self) -> str:
        """Preserve the words and their order, ignoring capitalization."""
        return self.case.spelling.casefold()

    def marked(self) -> bool:
        """Require a unique explicit pairing and no earlier occurrence of its text."""
        return bool(self.case.spelling) and not self.case.seen

    def panels(self) -> Iterator[str]:
        """Separate actual first uses from constructed shortenings and missing labels."""
        if self.case.kind in {"later", "plain"}:
            yield "bare"
            if self.case.answer.isalpha():
                yield "bare-letters"
            if self.guess.choices["align"] != self.guess.choices["common"]:
                yield "bare-switch"
        if not self.marked():
            return
        primary = "constructed" if self.case.kind == "contract" else "natural"
        yield primary
        if primary == "natural":
            yield self.case.kind
            if self.case.kind == "later" and self.case.answer.isalpha():
                yield "later-letters"
        if self.guess.choices["align"] != self.guess.choices["common"]:
            yield primary + "-switch"
        if self.case.prompt.same >= 5 and not self.guess.known:
            yield primary + "-new"
        if not self.guess.shared_label:
            yield primary + "-separate"
        if self.reachable:
            yield primary + "-possible"
        if self.case.answer.isalpha():
            yield primary + "-letters"


def key(c: Example) -> str:
    """Make the within-initial selection independent of answers and methods."""
    return hashlib.sha256(f"{c.page}/{c.row}/{c.cut}".encode()).hexdigest()


def requests(split: str, j: str) -> dict[str, list[Example]]:
    """Load all references for reporting eligibility flow."""
    result: dict[str, list[Example]] = defaultdict(list)
    for row in examples(split, j):
        result[row.prompt.short].append(row)
    return dict(result)


def trials(split: str, flow: Counter[str], *, supply: bool = True) -> Iterator[Trial]:
    """Join the recorded answers back to the article, checking the prompt digest."""
    for j in INITIALS:
        training = Groups(examples("train", j))
        queries = requests(split, j)
        flow["types"] += len(training.earlier)
        for k, rows in queries.items():
            for r in rows:
                flow["all-" + r.kind] += 1
                if k in training.earlier:
                    flow["ambiguous-" + r.kind] += 1
                    flow["seen-" + r.kind] += r.seen
        yield from match(
            split,
            j,
            training,
            {s: v for s, v in queries.items() if s in training.earlier},
            supply=supply,
        )
        del training


def match(
    split: str,
    j: str,
    training: Groups,
    queries: dict[str, list[Example]],
    *,
    supply: bool,
) -> Iterator[Trial]:
    """In a separate diagnostic supply the correct long form when attested."""
    order = sorted(queries)
    inputs = {x: [r.prompt for r in queries[x] if r.spelling] for x in order}
    controls = (
        observed(j, training, {k: v for k, v in inputs.items() if v}) if supply else {}
    )
    saved = answers(split, j)
    for x in order:
        forms = Counter(t.spelling.casefold() for t in training.earlier[x])
        top = sorted(forms, key=lambda f: (-forms[f], f))[:2]
        roles = Inherited(training.later[x], training.earlier[x])
        for row in queries[x]:
            guess = next(saved)
            if tag(row.prompt) != guess.tag or not all(
                name in forms for name in guess.choices.values()
            ):
                raise ValueError("Unmatched prediction")
            name = row.spelling.casefold()
            restored = None
            if supply and name:
                prior = controls[x].votes(row.prompt).ordinary
                baseline = best(prior, "")
                if baseline != guess.followers["plain"]:
                    raise ValueError("Altered local votes")
                restored = Support(prior, baseline).check(roles.by_name[name])
            yield Trial(
                row,
                guess,
                name in forms,
                name in roles.by_name and bool(roles.by_name[name]),
                restored,
                top[int(name == top[0])],
            )
    if next(saved, None):
        raise ValueError("Trailing answers")


@dataclass
class Changes:
    """Pair the answers and keep their differences grouped by spelling and page."""

    different: int = 0
    gained: int = 0
    lost: int = 0
    by_type: Counter[str] = field(default_factory=Counter)
    by_page: Counter[int] = field(default_factory=Counter)

    def add(self, q: Example, old: str, new: str, truth: str) -> None:
        """Count misses on both sides as changes with no net gain."""
        if old == new:
            return
        self.different += 1
        self.gained += new == truth
        self.lost += old == truth
        net = int(new == truth) - int(old == truth)
        if net:
            self.by_type[q.prompt.short] += net
            self.by_page[q.page] += net

    def report(self, label: str, key: str, types: Counter[str]) -> None:
        """Give each short spelling equal weight, then leave out one at a time."""
        net = self.gained - self.lost
        deleted = [net - self.by_type[x] for x in types]
        equal = sum(self.by_type[x] / n for x, n in types.items()) / len(types)
        print(
            "changes",
            label,
            key,
            self.different,
            self.gained,
            self.lost,
            net,
            round(equal, 6),
            min(deleted),
            max(deleted),
            sum(n > 0 for n in self.by_type.values()),
            sum(n < 0 for n in self.by_type.values()),
            sum(n > 0 for n in self.by_page.values()),
            sum(n < 0 for n in self.by_page.values()),
        )


@dataclass
class Measures:
    """Include failures and absent candidates in each displayed denominator."""

    types: Counter[str] = field(default_factory=Counter)
    pages: set[int] = field(default_factory=set)
    forms: Counter[str] = field(default_factory=Counter)
    words: Counter[str] = field(default_factory=Counter)
    names: dict[str, Changes] = field(default_factory=lambda: defaultdict(Changes))
    positions: dict[str, Changes] = field(default_factory=lambda: defaultdict(Changes))

    def add(self, t: Trial) -> None:
        """Count per spelling and per page as well as per mention."""
        q = t.case
        self.types[q.prompt.short] += 1
        self.pages.add(q.page)
        f = self.forms
        f["n"] += 1
        f["possible"] += t.reachable
        f["repeat"] += t.repeat
        readings = t.guess.choices
        words = t.guess.followers
        for k, v in readings.items():
            f[k] += v == t.form()
        for k, v in words.items():
            self.words[k] += v == q.answer
        self.words["supplied"] += t.upper == q.answer
        if t.marked():
            for old in ("common", "literal", "passage", "rotate", "separate"):
                self.names["align/" + old].add(
                    q, readings[old], readings["align"], t.form()
                )
        if q.kind in {"later", "contract", "plain"}:
            for new, old in (
                ("chosen", "plain"),
                ("chosen", "pool"),
                ("chosen", "displace"),
                ("tie_chosen", "plain"),
                *(
                    (p + "_read", k)
                    for p in ("full", "closer", "ties")
                    for k in ("plain", p + "_all", p + "_mixed")
                ),
            ):
                self.positions[new + "/" + old].add(q, words[old], words[new], q.answer)
            if t.upper is not None:
                self.positions["supplied/plain"].add(
                    q, words["plain"], t.upper, q.answer
                )

    def report(self, label: str) -> None:
        """Display every primary count and paired comparison for a panel."""
        size = self.forms["n"], len(self.types), len(self.pages)
        if label.startswith(("bare", "later", "constructed")):
            print(
                "next",
                label,
                *size,
                *(self.words[k] for k in NEXT),
                "-" if label.startswith("bare") else self.words["supplied"],
            )
            for part, result in sorted(self.positions.items()):
                if part.startswith("supplied/") and label.startswith("bare"):
                    continue
                result.report(label, part, self.types)
        if not label.startswith("bare"):
            print(
                "expand",
                label,
                *size,
                self.forms["possible"],
                self.forms["repeat"],
                *(self.forms[k] for k in EXPAND),
            )
            for part, result in sorted(self.names.items()):
                result.report(label, part, self.types)


def summarize(split: str) -> None:
    """Report the entire stream with descriptive panels and spelling-matched pairs."""
    flow: Counter[str] = Counter()
    totals: dict[str, Measures] = defaultdict(Measures)
    paired: dict[str, dict[str, dict[str, Trial]]] = defaultdict(dict)
    for t in trials(split, flow):
        for panel in t.panels():
            totals[panel].add(t)
            if panel in {"natural", "constructed"}:
                group = paired[panel].setdefault(t.case.prompt.short, {})
                if t.form() not in group or key(t.case) < key(group[t.form()].case):
                    group[t.form()] = t
    print("flow", dict(flow))
    print("expand panel n types pages possible repeat", *EXPAND)
    print("next panel n types pages", *NEXT, "supplied")
    print(
        "changes panel rules different gained lost net equal min max better_types worse_types better_pages worse_pages"
    )
    for name, m in sorted(totals.items()):
        m.report(name)
    for panel, groups in paired.items():
        exact: Counter[str] = Counter()
        wrong: Counter[str] = Counter()
        pairs = 0
        for subset in groups.values():
            if len(subset) < 2:
                continue
            a, b = sorted(subset.values(), key=lambda r: key(r.case))[:2]
            pairs += 1
            for k in EXPAND:
                x, y = a.guess.choices[k], b.guess.choices[k]
                exact[k] += x == a.form() and y == b.form()
                wrong[k] += x == b.form() and y == a.form()
        print("both", panel, pairs, *(f"{exact[k]}/{wrong[k]}" for k in EXPAND))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("split", choices=("dev", "test"))
    summarize(cli.parse_args().split)
