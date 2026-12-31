"""Write a complete expansion after a visible abbreviation and open mark."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.initials.inventory import following
from ai.training.initials.realign.grid import base
from ai.training.initials.realign.paths import TRAIN, WORK, markers, paths
from ai.training.initials.scan import examples
from ai.training.initials.score import Comparison, records

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.initials.realign.grid import Selection
    from ai.training.initials.realign.paths import Paths
    from ai.training.initials.realign.predict import Index
    from ai.training.initials.score import Row


PROVISIONAL = ("once", "cross", "later", "previous")
METHODS = ("near", "far", "caps", "keep", "of", "both", "single", *PROVISIONAL)
METHODS_PAGE = tuple("page-" + m for m in METHODS)
DISPLAY = ("literal", "match", *METHODS, *METHODS_PAGE)
type Book = dict[str, Selection]
type Matrix = dict[str, list[int]]
type Raw = tuple[int, int, str, str]


def reverse(split: str) -> Iterator[Raw]:
    """Retain every original string within two enclosing marks and of length 2-10."""
    with (WORK / "witnesses" / f"{split}.marked").open(encoding="utf-8") as file:
        for line in file:
            row, col, kind, short, name = line.removesuffix("\n").split("\t")
            if kind == "reverse":
                yield int(row), int(col), short, name


def qualifies(short: str, name: str) -> bool:
    """Test for an initial-letter path reaching both ends of the enclosed phrase."""
    words = tuple(name.split())
    return any(len(m) == len(words) for m in paths(words, short))


def direct(rows: Book) -> None:
    """Compare two direct literal completions after earlier S ( observations."""
    all_names: dict[str, Counter[str]] = defaultdict(Counter)
    matching: dict[str, Counter[str]] = defaultdict(Counter)
    for _, _, short, name in reverse("train"):
        all_names[short][name] += 1
        if qualifies(short, name):
            matching[short][name] += 1
    for label, counts in (("literal", all_names), ("match", matching)):
        for short, cells in counts.items():
            rows[short][label] = min(cells, key=lambda s, c=cells: (-c[s], s))


def writable(p: str) -> str:
    """Avoid projecting a parenthesis into the interior of the proposed passage."""
    return "" if set(p.split()) & {"(", ")"} else p


class Training:
    """Inspect the assignments given to each training abbreviation."""

    def __init__(self) -> None:
        """Load one index per ambiguous training occurrence for each assignment."""
        self.selected = {
            name: (WORK / (name + ".indices")).read_bytes() for name in PROVISIONAL
        }
        self.skip = markers()["0123"]
        self.i = 0

    def names(self, prior: str, options: Paths) -> tuple[str, ...]:
        """Return the whole Collection, retaining words which supplied no letter."""
        words = tuple(prior.split())
        if len(options) == 1:
            return (writable(" ".join(words[-len(options[0]) :])),) * len(METHODS)
        result = base(words, options, self.skip)
        result["single"] = ""
        for m, indices in self.selected.items():
            result[m] = options[indices[self.i]]
        self.i += 1
        names = {len(s): writable(" ".join(words[-len(s) :])) for s in options}
        names[0] = ""
        return tuple(names[len(result[m])] for m in METHODS)

    def stream(self) -> Iterator[tuple[str, str, tuple[str, ...]]]:
        """Preserve training page order for the page-count control."""
        with TRAIN.open(encoding="utf-8") as source:
            for line in source:
                _, page, _, _, p, short, masks = line.split("\t")
                yield page, short, self.names(p, tuple(masks.split()))
        if any(len(x) != self.i for x in self.selected.values()):
            raise ValueError("Inconsistent assignment length")


def inventory() -> dict[str, Matrix]:
    """Count attested names by occurrence and by distinct source page."""
    width = len(METHODS)
    counts: dict[str, Matrix] = defaultdict(dict)
    last = ""
    earlier: set[tuple[str, str, int]] = set()
    for page, short, names in Training().stream():
        if page != last:
            earlier.clear()
            last = page
        by_name = counts[short]
        for i, name in enumerate(names):
            if not name:
                continue
            if name not in by_name:
                by_name[name] = [0] * (2 * width)
            by_name[name][i] += 1
            key = short, name, i
            if key not in earlier:
                earlier.add(key)
                by_name[name][width + i] += 1
    return counts


def expand(columns: dict[str, Matrix]) -> Book:
    """Select the most attested whole passage, breaking ties in Unicode order."""
    answer: Book = defaultdict(dict)
    for short, names in columns.items():
        if not names:
            continue
        for i, method in enumerate((*METHODS, *METHODS_PAGE)):
            winner = min(names, key=lambda n, j=i, k=names: (-k[n][j], n))
            if names[winner][i]:
                answer[short][method] = winner
    return answer


def save(path: Path, book: Book) -> None:
    """Store only exact text before the closing mark, one row per visible S."""
    with path.open("w", encoding="utf-8") as out:
        out.write("\t".join(("short", *DISPLAY)) + "\n")
        for short, row in sorted(book.items()):
            out.write("\t".join((short, *(row.get(k, "") for k in DISPLAY))) + "\n")


def load() -> Book:
    """Read training decisions without consulting test queries or author text."""
    with (WORK / "inverse.tsv").open(encoding="utf-8") as file:
        if tuple(file.readline().split()[1:]) != DISPLAY:
            raise ValueError("Unexpected treatment order")
        book = {}
        for line in file:
            key, *values = line.removesuffix("\n").split("\t")
            book[key] = dict(zip(DISPLAY, values, strict=True))
    return book


def train() -> None:
    """Prepare the same response for every occurrence of a visible S (."""
    book = expand(inventory())
    print("indirect", len(book), flush=True)
    direct(book)
    print("either", len(book), flush=True)
    save(WORK / "inverse.tsv", book)


def prefix(s: str) -> bool:
    """Accept every visible uppercase token in the fixed length range."""
    return 2 <= len(s) <= 7 and s.isascii() and s.isalpha() and s.isupper()


def write(split: str) -> None:
    """Save decisions at every such opening, including those without evidence."""
    book = load()
    with (WORK / f"{split}.inverse").open("w", encoding="utf-8") as file:
        file.write("\t".join(("row", "column", "short", *DISPLAY)) + "\n")
        for e in examples(split):
            if e.prior and prefix(e.prior[-1]):
                s = e.prior[-1]
                values = book.get(s, {})
                file.write(
                    "\t".join(
                        (
                            str(e.row),
                            str(e.column),
                            s,
                            *(values.get(k, "") for k in DISPLAY),
                        )
                    )
                    + "\n"
                )


def inputs(split: str) -> Iterator[tuple[Row, str, Selection]]:
    """Join future text only after completing the whole prediction file."""
    with (WORK / f"{split}.inverse").open(encoding="utf-8") as f:
        if tuple(f.readline().split()[3:]) != DISPLAY:
            raise ValueError("Unexpected writer order")
        for r in records(split):
            e = r.example
            if not e.prior or not prefix(e.prior[-1]):
                continue
            row, col, s, *out = next(f).removesuffix("\n").split("\t")
            if (int(row), int(col), s) != (e.row, e.column, e.prior[-1]):
                raise ValueError("Input changed")
            yield r, s, dict(zip(DISPLAY, out, strict=True))
        if f.readline():
            raise ValueError("Extra output")


class Reference(NamedTuple):
    """Check against actual subsequent text at all eligible prefixes."""

    openings: dict[Index, tuple[str, str]]
    known: set[tuple[str, str]]

    @classmethod
    def prepare(cls, split: str) -> Reference:
        """Identify previous literal reverse appearances regardless of letter case in L."""
        found = {(r, c): (s, name) for r, c, s, name in reverse(split)}
        sought = {(s, n.casefold()) for s, n in found.values()}
        known = {
            (s, n.casefold())
            for _, _, s, n in reverse("train")
            if (s, n.casefold()) in sought
        }
        return cls(found, known)


class Score:
    """Evaluate the whole passage, and the first and next two tokens separately."""

    def __init__(self) -> None:
        """Keep absent answers and repeated abbreviation spellings in the denominator."""
        self.n: Counter[str] = Counter()
        self.hits: dict[str, Counter[str]] = defaultdict(Counter)
        self.paired: dict[tuple[str, str, str], Comparison] = defaultdict(Comparison)
        self.seen: set[tuple[str, str]] = set()

    def tally(self, task: str, short: str, choices: Selection, goal: str) -> None:
        """Tabulate gains and losses by visible abbreviation."""
        self.n[task] += 1
        for m, out in choices.items():
            self.hits[task][m] += bool(out and out == goal)
        if not goal:
            goal = "\0"
        for a, b in (
            ("cross", "literal"),
            ("fall-cross", "match"),
            ("back-cross", "literal"),
            ("page-cross", "cross"),
        ):
            if a in choices and b in choices and choices[a] != choices[b]:
                self.paired[(task, a, b)].add(short, choices[a], choices[b], goal)
        for prefix_ in ("", "page-", "fall-", "back-"):
            for a, b in (
                ("cross", "near"),
                ("cross", "of"),
                ("cross", "keep"),
                ("cross", "caps"),
                ("cross", "once"),
                ("later", "cross"),
                ("later", "previous"),
            ):
                x = choices.get(prefix_ + a, "")
                y = choices.get(prefix_ + b, "")
                if x != y:
                    self.paired[(task, prefix_ + a, prefix_ + b)].add(short, x, y, goal)

    def add(self, r: Row, s: str, raw: Selection, truth: Reference) -> None:
        """Grade after the fact, checking for literal reversal separately."""
        e = r.example
        short, name = truth.openings.pop((e.row, e.column), (s, ""))
        if short != s or name.split()[: min(5, len(name.split()))] != list(
            e.later[: min(5, len(name.split()))]
        ):
            raise ValueError("Unexpected future text")
        out = {
            **raw,
            **{"fall-" + k: raw["match"] or raw[k] for k in METHODS},
            **{"back-" + k: raw["literal"] or raw[k] for k in METHODS},
        }
        self.tally("all", s, out, name)
        for width, label in ((1, "z"), (2, "pair")):
            lead = {k: " ".join(v.split()[:width]) for k, v in out.items()}
            lead["original"] = r.outputs[label + ".literal"]
            self.tally(label, s, lead, following(e.later, width))
        self.tally(
            "proposed", s, {k: ("yes" if v else "") for k, v in out.items()}, "yes"
        )
        if not name:
            return
        self.tally("complete", s, out, name)
        if not qualifies(s, name):
            return
        self.tally("letters", s, out, name)
        self.tally(
            "folded", s, {k: v.casefold() for k, v in out.items()}, name.casefold()
        )
        pair = (s, name.casefold())
        if "clear" in r.location.groups:
            self.tally("clear", s, out, name)
        if pair not in self.seen:
            self.seen.add(pair)
            self.tally("first", s, out, name)
        if pair not in truth.known:
            self.tally("unseen", s, out, name)
        if s[0] != "O":
            self.tally("other", s, out, name)

    def report(self) -> None:
        """Report all main answers and the extremes after omitting one spelling."""
        methods = (
            *DISPLAY,
            *("fall-" + k for k in METHODS),
            *("back-" + k for k in METHODS),
            "original",
        )
        print("task n", *methods)
        for g, n in self.n.items():
            print(g, n, *(self.hits[g].get(k, "-") for k in methods))
        print(
            "task method versus changed won lost net S+ S0_changed S- omit_min omit_max"
        )
        for key, p in sorted(self.paired.items()):
            print(*key, *p.totals())


def score(split: str) -> None:
    """Check the visible abbreviations against all independent raw reverse marks."""
    truth = Reference.prepare(split)
    totals = Score()
    for r, s, row in inputs(split):
        totals.add(r, s, row, truth)
    if truth.openings:
        raise ValueError("Missed reverse mark")
    totals.report()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("train", "dev", "test"))
    parser.add_argument("--score", action="store_true")
    args = parser.parse_args()
    if args.part == "train":
        train()
    else:
        (score if args.score else write)(args.part)
