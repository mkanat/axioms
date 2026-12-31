"""Verify every prompt, the reuse flags, exact responses through End and controls."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.unpaired.checks.overlap import (
    ROOT,
    Inventory,
    Screens,
    novel,
    windows,
)
from ai.training.editions.unpaired.checks.replay import (
    FIELDS,
    HEADER,
    METHODS,
    forecasts,
)

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.editions.unpaired.checks.overlap import Words

END = "[End]"
CONDITIONS = ("second", "first", "third", "shuffle", "nearby", "oracle", "random")
STANDARD = (
    "six",
    "clear",
    "novel",
    "hard",
    "k6_six",
    "k6_hard",
    "start_six",
    "start_hard",
    "start_full",
    "start_changed",
    "start_two_new",
    "k6_full",
    "k6_two_new",
)
EXTRA = ("strict_six", "start_unseen", "start_strict", "k6_unseen", "k6_strict")
ALTERNATIVES = (*CONDITIONS[2:], *METHODS[1:])
SUMMARY = (
    "direction",
    "panel",
    "n",
    "second",
    "missing",
    "first",
    "first_missing",
    "both_available",
    "gains",
    "losses",
    "first_blocked_gains",
    "second_blocked_losses",
    *ALTERNATIVES,
)
type Key = tuple[str, str, str, str]


class Passage(NamedTuple):
    """Preserve the raw references for checking the prepared prompts."""

    book: str
    x: Words
    y: Words
    clear: bool
    literal: bool
    novel: tuple[bool, ...]


def passages(data: Inventory, screens: Screens, root: Path) -> list[Passage]:
    """Rebuild the evaluation rows independently, including their addresses."""
    a, b = root.name.split("-")
    result = []
    with (root / "evaluation.tsv").open(encoding="utf-8") as f:
        rows = zip(data.references, data.target(a), data.target(b), f, strict=True)
        for i, (ref, x, y, line) in enumerate(rows):
            if line != f"{i}\t{ref}\t{' '.join(x)}\t{' '.join(y)}\n":
                raise ValueError(f"Changed evaluation data in {root} at row {i}")
            result.append(
                Passage(
                    ref.split()[0],
                    x,
                    y,
                    i not in screens.projected,
                    i not in screens.literal,
                    novel(x, y, screens.train),
                )
            )
    return result


def questions(rows: list[Passage], root: Path) -> Iterator[tuple[Passage, int]]:
    """Check order by visible tokens and require each opening exactly once."""
    next_cut = [0] * len(rows)
    previous: tuple[int, Words, Words] = (-1, (), ())
    with (
        (root / "positions.tsv").open(encoding="ascii") as p,
        (root / "requests.tsv").open(encoding="utf-8") as f,
    ):
        for pos, line in zip(p, f, strict=True):
            i, k, clear, unseen = map(int, pos.split())
            if not 0 <= i < len(rows) or k != next_cut[i]:
                raise ValueError(f"Missing or repeated opening {i} {k}")
            r = rows[i]
            prefix = r.y[:k]
            key = (k, r.x, prefix)
            if (
                k > len(r.y)
                or key < previous
                or line != f"{' '.join(r.x)}\t{' '.join(prefix)}\n"
            ):
                raise ValueError(f"Misordered or incorrect prompt {i} {k}")
            if (clear, unseen) != (r.clear, r.novel[k]):
                raise ValueError(f"Different overlap flags {i} {k}")
            previous = key
            next_cut[i] += 1
            yield r, k
    if next_cut != [len(r.y) + 1 for r in rows]:
        raise ValueError("Incomplete request file")


class Trial(NamedTuple):
    """One scoring length, its expected text, and any required new spellings."""

    panels: list[str]
    expected: Words
    fresh: set[str]


def full_panels(r: Passage, k: int, screens: Screens, required: set[str]) -> list[str]:
    """Separate endings with one unseen run from endings with all runs unseen."""
    rest = r.y[k:]
    tag = "start" if k == 0 else "k6"
    names = [tag + "_full"]
    if not k and r.x != rest:
        names.append("start_changed")
    if len(required) < 2:
        return names
    names.append(tag + "_two_new")
    if r.clear and r.literal and len(rest) >= 6:
        shown = set(windows(r.x, 6)).union(windows(r.y[:k], 6))
        unseen = [
            s not in screens.train and s not in screens.dev and s not in shown
            for s in windows(rest, 6)
        ]
        if any(unseen):
            names.append(tag + "_unseen")
        if all(unseen):
            names.append(tag + "_strict")
    return names


def trials(r: Passage, k: int, screens: Screens) -> Iterator[Trial]:
    """Select the groups after writing. Keep Start and six supplied positions distinct."""
    rest = r.y[k:]
    visible = set(r.x).union(r.y[:k])

    def new(words: Words) -> set[str]:
        return {w for w in words if w[0].isalnum() and w not in visible}

    if len(rest) >= 6:
        six = rest[:6]
        required = new(six)
        hard = r.clear and r.novel[k] and len(required) >= 2
        names = ["start_six"] if k == 0 else ["six"]
        if hard:
            names.append("start_hard" if not k else "hard")
        if k:
            if r.clear:
                names.append("clear")
            if r.novel[k]:
                names.append("novel")
            if hard and r.literal and six not in screens.dev:
                names.append("strict_six")
        if k == 6:
            names.append("k6_six")
            if hard:
                names.append("k6_hard")
        yield Trial(names, six, required)
    if k not in {0, 6} or (k == 6 and len(rest) < 6):
        return
    required = new(rest)
    yield Trial(full_panels(r, k, screens, required), (*rest, END), required)


def validate(answer: Words, k: int) -> None:
    """Require one terminal marker at long openings and stop at six elsewhere."""
    complete = k in {0, 6}
    if not answer or END in answer[:-1]:
        raise ValueError(f"Missing answer or internal End at opening {k}")
    if (not complete and len(answer) > 6) or (
        (complete or len(answer) != 6) and answer[-1] != END
    ):
        raise ValueError(f"Malformed response at opening {k}")


def responses(lines: tuple[str, ...], k: int) -> dict[tuple[str, str], Words]:
    """Check the methods that should ignore changes to the passage pairing."""
    answers = {}
    margins = {}
    for name, line in zip(CONDITIONS, lines, strict=True):
        cells = line.removesuffix("\n").split("\t")
        if len(cells) != len(HEADER) or int(cells[0]) != k:
            raise ValueError("Mismatched record")
        fields = cells[len(FIELDS) :]
        margins[name] = fields[-3:]
        for writer, raw in zip(METHODS, fields, strict=True):
            if name == "second" or writer == "strong":
                words = tuple(raw.split())
                validate(words, k)
                answers[(name, writer)] = words
    for a, b in (("second", "shuffle"), ("second", "nearby"), ("oracle", "random")):
        if margins[a] != margins[b]:
            raise ValueError(f"Changed unpaired forecasts between {a} and {b}")
    if len({v[0] for v in margins.values()}) != 1:
        raise ValueError("Literal copy changed with the training data")
    return answers


@dataclass
class Count:
    """Count each individual prediction directly, keeping disagreements paired."""

    n: int = 0
    exact: int = 0
    differ: int = 0
    gains: int = 0
    losses: int = 0
    missing: int = 0
    available: int = 0
    blocked_gains: int = 0
    blocked_losses: int = 0

    def add(
        self,
        target: Words,
        base: Words,
        other: Words,
        *,
        missing: bool,
        main_missing: bool,
    ) -> None:
        """Count missing spellings and reject impossible exact responses."""
        self.n += 1
        self.exact += target == other
        self.differ += base != other
        self.gains += base == target and base != other
        self.losses += other == target and base != other
        self.missing += missing
        self.available += not (missing or main_missing)
        self.blocked_gains += missing and base == target
        self.blocked_losses += main_missing and other == target
        if (missing and target == other) or (main_missing and target == base):
            raise ValueError("Exact response requires an unavailable spelling")

    def official(self) -> tuple[int, ...]:
        """Provide the five quantities in the writing study."""
        return self.n, self.exact, self.differ, self.gains, self.losses


def vocabulary(path: Path) -> set[str]:
    """Take all target tokens retained by the given training condition."""
    with path.open(encoding="utf-8") as f:
        return {word for line in f for word in line.split("\t")[1].split()}


def verify(counts: dict[Key, Count], path: Path) -> None:
    """Check denominators and paired scores by book against the issued totals."""
    remaining = {key for key in counts if key[1] in STANDARD}
    with path.open(encoding="utf-8") as f:
        if next(f).split() != [
            "direction",
            "book",
            "panel",
            "condition",
            "writer",
            "n",
            "exact",
            "differ",
            "gains",
            "losses",
        ]:
            raise ValueError("Changed book table")
        for line in f:
            direction, book, panel, condition, writer, *fields = line.split()
            if (
                panel not in STANDARD
                or condition not in CONDITIONS
                or (condition != "second" and writer != "strong")
            ):
                continue
            key = (book, panel, condition, writer)
            expected = counts.get(key, Count())
            if (
                direction != path.parent.name
                or tuple(map(int, fields)) != expected.official()
            ):
                raise ValueError(f"Different official score for {direction} {key}")
            if expected.n:
                remaining.remove(key)
    if remaining:
        raise ValueError(f"Missing {len(remaining)} book records")


def report(direction: str, counts: dict[Key, Count]) -> None:
    """Report the same questions for all writers and inspect vocabulary restrictions."""
    for panel in (*STANDARD, *EXTRA):
        totals: dict[str, list[Count]] = defaultdict(list)
        for (_, group, condition, writer), value in counts.items():
            if group == panel:
                totals[condition if writer == "strong" else writer].append(value)
        second = totals["second"]
        first = totals["first"]
        print(
            direction,
            panel,
            sum(v.n for v in second),
            sum(v.exact for v in second),
            sum(v.missing for v in second),
            sum(v.exact for v in first),
            sum(v.missing for v in first),
            sum(v.available for v in first),
            sum(v.gains for v in first),
            sum(v.losses for v in first),
            sum(v.blocked_gains for v in first),
            sum(v.blocked_losses for v in first),
            *(sum(v.exact for v in totals[name]) for name in ALTERNATIVES),
            sep="\t",
            flush=True,
        )


def check(direction: str, data: Inventory, screens: Screens) -> None:
    """Check sealed forecasts and report additional tests of reuse."""
    root = ROOT / "cohort" / direction
    out = ROOT / "write" / direction
    rows = passages(data, screens, root)
    vocab = {c: vocabulary(root / "pairs" / f"{c}.tsv") for c in CONDITIONS}
    counts: dict[Key, Count] = defaultdict(Count)
    ledgers = [forecasts(out / f"{c}.tsv") for c in CONDITIONS]
    for (r, k), lines in zip(
        questions(rows, root), zip(*ledgers, strict=True), strict=True
    ):
        answers = responses(lines, k)
        source = set(r.x)
        source.add(END)
        for (condition, writer), prediction in answers.items():
            if any(
                word not in source and word not in vocab[condition]
                for word in prediction
            ):
                raise ValueError(f"Unavailable word in {condition} {writer} output")
        for trial in trials(r, k, screens):
            target = trial.expected
            complete = target[-1] == END
            main = answers[("second", "strong")]
            if not complete:
                main = main[:6]
            absent = {c: not trial.fresh.issubset(words) for c, words in vocab.items()}
            for (condition, writer), prediction in answers.items():
                other = prediction if complete else prediction[:6]
                for panel in trial.panels:
                    counts[(r.book, panel, condition, writer)].add(
                        target,
                        main,
                        other,
                        missing=absent[condition],
                        main_missing=absent["second"],
                    )
    verify(counts, out / "by_book.tsv")
    report(direction, counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("directions", nargs="+")
    args = parser.parse_args()
    inventory = Inventory.read(args.split)
    overlap = Screens.build(inventory)
    print(*SUMMARY, sep="\t", flush=True)
    for item in args.directions:
        check(item, inventory, overlap)
