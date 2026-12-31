"""Score all visible opportunities and distinguish new spellings from new uses."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.initials.discover import WORK
from ai.training.initials.inventory import following
from ai.training.initials.novel import labels, locations
from ai.training.initials.scan import examples

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.initials.novel import Location
    from ai.training.initials.scan import Example

type Outputs = dict[str, str]
MODES = ("given", "z", "pair")
ALL = "all"
FORM = "form"


class Row(NamedTuple):
    """Join a previously saved proposal to an actual continuation and its location."""

    example: Example
    location: Location
    outputs: Outputs


def records(split: str) -> Iterator[Row]:
    """Check every coordinate using literal tabs, preserving quote tokens and blanks."""
    with (WORK / f"{split}.choices").open(encoding="utf-8") as f:
        header = f.readline().rstrip("\n").split("\t")
        if header[:2] != ["row", "col"] or len(set(header)) != len(header):
            raise ValueError("Unexpected output header")
        for line, e, place in zip(f, examples(split), locations(split), strict=True):
            r, c, *values = line.rstrip("\n").split("\t")
            if (e.row, e.column) != (int(r), int(c)) or (e.row, e.column) != (
                place.row,
                place.col,
            ):
                raise ValueError("Inconsistent opening")
            yield Row(e, place, dict(zip(header[2:], values, strict=True)))


def method(k: str) -> str:
    """Use a period only for the methods which can predict unrestricted text."""
    return k.partition(".")[0] if "." in k else "given"


def primary(mode: str) -> tuple[str, ...]:
    """Keep paired counts on the main open rule, its checks and the filtered subset."""
    if mode == "given":
        return ("mix", "revised", "simple", "few", "frequent", "case", "skip", "two")
    return tuple(
        f"{mode}.{k}"
        for k in (
            "simple",
            "few",
            "frequent",
            "revised",
            "prefer",
            "skip",
            "caps",
            "equal",
            "reverse",
            "typed",
            "override",
        )
    )


class Comparison:
    """Tabulate individual changes and net changes per page."""

    def __init__(self) -> None:
        """Start without a preference on any page."""
        self.changed = 0
        self.gain = 0
        self.loss = 0
        self.page: Counter[str] = Counter()

    def add(self, page: str, better: str, old: str, target: str) -> None:
        """Count unchanged prompts on the same pages as changes."""
        self.page.setdefault(page, 0)
        if better != old:
            self.changed += 1
            self.gain += better == target
            self.loss += old == target
            self.page[page] += int(better == target) - int(old == target)

    def totals(self) -> tuple[int, ...]:
        """Keep ties, the total effect, and both extremes after removing one page."""
        values = list(self.page.values())
        net = self.gain - self.loss
        return (
            self.changed,
            self.gain,
            self.loss,
            net,
            sum(x > 0 for x in values),
            sum(x == 0 for x in values),
            sum(x < 0 for x in values),
            net - max(values, default=0),
            net - min(values, default=0),
        )


class Counts:
    """Collect single-writer and paired results for prespecified groups."""

    def __init__(self, keys: Outputs) -> None:
        """Avoid counting the switches themselves as output proposals."""
        self.trials: Counter[str] = Counter()
        self.hits: dict[str, Counter[str]] = defaultdict(Counter)
        self.blanks: Counter[str] = Counter()
        self.comparisons: dict[tuple[str, str], Comparison] = defaultdict(Comparison)
        self.keys = {
            m: tuple(k for k in keys if method(k) == m and "#" not in k) for m in MODES
        }
        self.tracked = {m: primary(m) for m in MODES}
        self.known, self.folded = labels()

    def compare(self, row: Row, mode: str, answer: str) -> None:
        """Compare each proposal with the same literal alternative."""
        keys = self.tracked[mode]
        out = row.outputs
        page = row.location.page
        base = out["literal" if mode == "given" else mode + ".literal"]
        for k in keys:
            self.comparisons[(k, "literal")].add(page, out[k], base, answer)
        if mode != "given":
            revised = out[mode + ".revised"]
            self.comparisons[(mode + ".prefer", "revised")].add(
                page, out[mode + ".prefer"], revised, answer
            )
            for k in ("simple", "few", "frequent", "skip", "equal"):
                self.comparisons[(mode + ".revised", k)].add(
                    page, revised, out[mode + "." + k], answer
                )

    def triggers(self, row: Row, mode: str, answer: str) -> None:
        """Check all proposed short spellings including commitments that change nothing."""
        out = row.outputs
        projected = out["revised"]
        for name, flag in (("revised", "use"), ("prefer", "prefer")):
            if out[mode + ".#" + flag] == "0":
                continue
            result = out[mode + "." + name]
            if not projected or result.split()[0] != projected:
                raise ValueError("Inconsistent commitment")
            group = mode + "." + name
            groups = [group]
            if projected not in self.known:
                groups.append(group + ".novel")
            if projected not in self.folded:
                groups.append(group + ".folded")
            if result != out[mode + ".literal"]:
                groups.append(group + ".change")
            for g in groups:
                self.trials[g] += 1
                self.hits[g][FORM] += bool(row.example.answer())
                self.hits[g]["same"] += result == out[mode + ".literal"]
                for k in self.keys[mode]:
                    self.hits[g][k] += out[k] == answer

    def add(self, row: Row) -> None:
        """Include all openings in the main test regardless of the actual answer."""
        e = row.example
        expected = {
            "given": e.answer(),
            "z": following(e.later, 1),
            "pair": following(e.later, 2),
        }
        correct = []
        for m, answer in expected.items():
            if not answer:
                continue
            for k in self.keys[m]:
                v = row.outputs[k]
                if not v:
                    self.blanks[k] += 1
                elif v == answer:
                    correct.append(k)
            self.compare(row, m, answer)
            if m != "given":
                self.triggers(row, m, answer)
        for g in (ALL, *row.location.groups):
            self.trials[g] += 1
            self.hits[g].update(correct)

    def report(self) -> None:
        """Show raw successes and group sizes, with no fractional credit for alternatives."""
        print("Commitments are counted even if the literal answer agreed.")
        for m, keys in self.keys.items():
            print(m, *keys)
            for g, n in self.trials.items():
                if m == "given" and g in {"all", "lead", "body", "clear", "start"}:
                    continue
                if "." in g and not g.startswith(m + "."):
                    continue
                print(g, n, *(self.hits[g][k] for k in keys))
            print("unanswered", *(self.blanks[k] for k in keys))
        print("row against changed gain loss net wins ties losses omit_min omit_max")
        for (k, baseline), c in self.comparisons.items():
            print(k, baseline, *c.totals())
        print("proposal total actual_upper same right literal")
        for g, n in self.trials.items():
            if "." in g:
                m = method(g)
                print(
                    g,
                    n,
                    self.hits[g][FORM],
                    self.hits[g]["same"],
                    self.hits[g][
                        g.removesuffix(".novel")
                        .removesuffix(".change")
                        .removesuffix(".folded")
                    ],
                    self.hits[g][m + ".literal"],
                )


def run(split: str) -> None:
    """Process in paragraph order and fail if no comparisons are available."""
    rows = records(split)
    first = next(rows)
    scores = Counts(first.outputs)
    scores.add(first)
    for row in rows:
        scores.add(row)
    scores.report()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    run(parser.parse_args().split)
