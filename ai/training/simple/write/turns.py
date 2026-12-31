"""Measure how many individual decisions a correct continuation needed."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.write.decisions import PASS, ROLE, Ledger
from ai.training.simple.write.prepare import PARTS, WORK
from ai.training.simple.write.run import path

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.simple.write.decisions import Article, Row

RULES = (
    "paired",
    "base",
    "target",
    "stable",
    "near",
    "concur_literal",
    "concur_donor",
    "concur_one",
    "concur_swap",
    "concur_stay",
    "vote",
    "literal",
    "only1",
    "only2",
    "only3",
)


def blocks(words: Row) -> Iterator[Row]:
    """Yield all complete sixes without crossing a row boundary."""
    for i in range(len(words) - 5):
        yield words[i : i + 6]


class Recovery(NamedTuple):
    """One exact six for at least one of the policies."""

    page: int
    cut: int
    words: Row
    successes: tuple[str, ...]
    required: str
    source: bool
    opening: bool
    absent_word: bool


def dependency(a: Article, cut: int) -> str:
    """Classify differences along an exact reply using the Simple-first ballot."""
    operations = []
    for i in range(cut, cut + 6):
        point = a.points[i]
        if point[a.labels["base"]] == a.text[i]:
            operations.append(".")
        else:
            code = a.trace[i][20]
            if code == PASS:
                raise ValueError("A joint decision is required")
            operations.append("L" if code < ROLE else "Z" if code == ROLE else "P")
    return "".join(operations)


def hits(a: Article) -> Iterator[Recovery]:
    """Recover a match exactly when all six correct prefixes agree."""
    decisions = {m: a.answers(m) for m in RULES if not m.startswith("only")}
    present = set(blocks(a.source))
    visible: set[Row] = set()
    seen = set(a.source)
    for cut, words in enumerate(blocks(a.text)):
        if not cut:
            continue
        seen.add(a.text[cut - 1])
        if cut >= 6:
            visible.add(a.text[cut - 6 : cut])
        accepted = [m for m, d in decisions.items() if d[cut : cut + 6] == words]
        for i in (1, 2, 3):
            if (
                decisions["paired"][cut : cut + i] == words[:i]
                and decisions["base"][cut + i : cut + 6] == words[i:]
            ):
                accepted.append("only" + str(i))
        if not accepted:
            continue
        operations = dependency(a, cut) if "paired" in accepted else ""
        yield Recovery(
            a.page,
            cut,
            words,
            tuple(accepted),
            operations,
            words in present,
            words in visible,
            any(w not in seen for w in words),
        )


def repeated(file: Path, ids: dict[str, int], sought: set[Row]) -> set[Row]:
    """Independently scan both training sides, token by token."""
    found: set[Row] = set()
    with file.open(encoding="utf-8") as f:
        for line in f:
            for field in line.split("\t"):
                row = tuple(map(ids.__getitem__, field.split()))
                found.update(w for w in blocks(row) if w in sought)
    return found


def tags(r: Recovery, *, fresh: bool, letters: bool) -> Iterator[str]:
    """Mark both positive and negative controls."""
    yield "all"
    yield "in_source" if r.source else "outside_source"
    if fresh:
        yield "new"
        if letters:
            yield "new_letters"
        if r.absent_word:
            yield "new_word"
    if "paired" not in r.successes or "base" in r.successes:
        return
    for scope in ("gain", "new_gain") if fresh else ("gain",):
        yield scope
        yield f"{scope}_count_{6 - r.required.count('.')}"
        yield f"{scope}_last_{len(r.required.rstrip('.'))}"
        yield f"{scope}_first_{7 - len(r.required.lstrip('.'))}"
        for letter, kind in (("L", "literal"), ("Z", "zero"), ("P", "positive")):
            if letter in r.required:
                yield f"{scope}_{kind}"
        if "L" in r.required and "P" in r.required:
            yield f"{scope}_both"


class Tally:
    """Keep the number of distinct articles and replies alongside every count."""

    def __init__(self) -> None:
        """Start with an empty set of supporting articles."""
        self.scores: Counter[str] = Counter()
        self.pages: set[int] = set()
        self.forms: set[Row] = set()
        self.per_page: Counter[int] = Counter()

    def add(self, r: Recovery) -> None:
        """Update aggregate counts."""
        self.scores.update(r.successes)
        self.pages.add(r.page)
        self.forms.add(r.words)
        self.per_page[r.page] += 1


def check(totals: dict[str, Tally], effects: Path) -> None:
    """Compare the independent reconstruction with the replies actually issued."""
    with effects.open(encoding="utf-8") as f:
        expected = {
            (r["group"], r["method"]): int(r["hits"])
            for r in csv.DictReader(f, delimiter="\t")
            if r["question"] == "six" and r["comparison"] == "base"
        }
    for m in RULES:
        if totals["all"].scores[m] != expected[("all", m)]:
            raise ValueError(f"Disagreement for {m}")
    if totals.get("new", Tally()).scores["paired"] != expected.get(
        ("new_six", "paired"), 0
    ):
        raise ValueError("Different exact six exposure")


def report(receipts: Ledger, rows: Iterable[Recovery], training: set[Row]) -> None:
    """Write an aggregate and a searchable list of gains without other text."""
    totals: defaultdict[str, Tally] = defaultdict(Tally)
    with path(receipts.prefix, "gains.tsv").open(
        "w", encoding="utf-8", newline=""
    ) as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(
            (
                "page",
                "cut",
                "operations",
                "new",
                "in_source",
                "letters",
                "absent_word",
                "literal_exact",
            )
        )
        for r in rows:
            fresh = not (r.source or r.opening or r.words in training)
            letters = all(receipts.words[w].isalpha() for w in r.words)
            for tag in tags(r, fresh=fresh, letters=letters):
                totals[tag].add(r)
            if "paired" in r.successes and "base" not in r.successes:
                writer.writerow(
                    (
                        r.page,
                        r.cut,
                        r.required,
                        int(fresh),
                        int(r.source),
                        int(letters),
                        int(r.absent_word),
                        int("concur_literal" in r.successes),
                    )
                )
    check(totals, path(receipts.prefix, "effects.tsv"))
    with path(receipts.prefix, "turns.tsv").open(
        "w", encoding="utf-8", newline=""
    ) as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(("group", "pages", "distinct", "max_page", *RULES))
        for tag, t in sorted(totals.items()):
            writer.writerow(
                (
                    tag,
                    len(t.pages),
                    len(t.forms),
                    max(t.per_page.values()),
                    *(t.scores[m] for m in RULES),
                )
            )


def main() -> None:
    """Check one paired cohort at a time."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=PARTS)
    part = parser.parse_args().part
    ledger = Ledger(WORK / part, WORK / f"{part}.questions")
    rows = [r for a in ledger for r in hits(a)]
    seen = repeated(WORK / "ordinary.pairs", ledger.ids, {r.words for r in rows})
    report(ledger, rows, seen)
    print(path(ledger.prefix, "turns.tsv"))


if __name__ == "__main__":
    main()
