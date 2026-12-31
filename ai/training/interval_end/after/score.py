"""Score visible and writer-supplied closings separately, including failed first steps."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.prefix.index import HERE
from ai.training.completion.index import Index
from ai.training.interval_end.after.panel import DEST, group, keep
from ai.training.interval_end.after.write import RULES
from ai.training.interval_end.population import document
from ai.training.interval_end.traces import decode
from ai.training.interval_end.write import STEPS

if TYPE_CHECKING:
    from collections.abc import Iterator
    from typing import TextIO

    from ai.training.interval_end.population import Document


class Trial(NamedTuple):
    """Preserve the complete reference and require z itself correct in the generated task."""

    book: str
    data: dict[str, str]
    ref: list[int]
    gap: list[int]
    valid: bool
    original: int
    runs: dict[str, list[int]]

    def eligible(self) -> Iterator[str]:
        """Count ordinary prompts before considering accuracy."""
        mode = self.data["mode"]
        yield mode
        yield self.book + "/" + mode
        if self.data["width_seen"] == "0":
            yield mode + "/absent_width"
        if self.gap[0] != self.gap[-1] and self.gap[0] > 0:
            yield mode + "/distinct"
        if self.data["xz"] == "0":
            yield mode + "/new"
        if self.data["seen"] == "0":
            yield mode + "/unseen"
        if len(self.gap) > 1:
            yield mode + "/long"
        if 0 not in self.ref:
            yield mode + "/full"
        if mode == "made":
            yield "changed" if self.data["z"] != self.data["before"] else "agrees"

    def exact(self, rule: str, k: int) -> bool:
        """Include a matched early End at all later positions."""
        return self.valid and self.runs[rule][:k] == self.ref[:k]


def trial(doc: Document, row: dict[str, str]) -> Trial:
    """Validate the visible opening before joining the withheld words."""
    p = int(row["p"])
    line = doc.rows[int(row["row"])]
    generated = row["mode"] == "made"
    end = p if generated else p - 1
    given = decode(row["opening"])
    z = int(row["z"])
    if given != line[max(0, end - 10) : end] or (not generated and line[end] != z):
        raise ValueError("Different opening")
    runs = {k: decode(row[k]) for k in RULES}
    if any(
        not t
        or 0 in t[:-1]
        or len(t) > STEPS - 1
        or (len(t) < STEPS - 1 and t[-1] != 0)
        for t in runs.values()
    ):
        raise ValueError("Invalid continuation")
    if runs["start"][0] != runs["once"][0]:
        raise ValueError("Mismatched first step")
    original = line[end] if end < len(line) else 0
    future = line[end + 1 : end + STEPS]
    if len(future) < STEPS - 1:
        future.append(0)
    gap = given[1 - int(row["d"]) :]
    return Trial(doc.name, row, future, gap, original == z, original, runs)


@dataclass(slots=True)
class Tally:
    """Count paired one-step disagreements and the exact longer continuations."""

    n: int = 0
    valid: int = 0
    changed: int = 0
    gained: int = 0
    lost: int = 0
    exact: Counter[int] = field(default_factory=Counter)

    def add(self, q: Trial, k: str) -> None:
        """Keep a failure to write z in the denominator."""
        self.n += 1
        self.valid += q.valid
        if q.runs[k][0] != q.runs["local"][0]:
            self.changed += 1
            self.gained += q.exact(k, 1)
            self.lost += q.exact("local", 1)
        for j in (1, 2, 3, 5):
            self.exact[j] += q.exact(k, j)

    def fields(self) -> list[int]:
        """Order the fields as in the output header."""
        return [
            self.n,
            self.valid,
            self.changed,
            self.gained,
            self.lost,
            *(self.exact[j] for j in (1, 2, 3, 5)),
        ]


def veto(q: Trial, d: Counter[str]) -> None:
    """Test incompatible observed prefixes and missing adjacency as distinct objections."""
    z = int(q.data["z"])
    prior = int(q.data["before"])
    opposite = q.data["seen"] == "1" and q.data["full"] == "0"
    missing = q.data["xz"] == "0"
    d["n"] += 1
    d["local"] += prior == q.original
    d["firm"] += q.valid
    d["seen_different"] += (prior if opposite else z) == q.original
    d["absent_pair"] += (prior if missing else z) == q.original
    d["changed"] += z != prior
    d["veto_changed"] += z != prior and not opposite


def alterations(q: Trial, f: TextIO, tab: Index) -> None:
    """Record each changed next token for concentration and novelty checks."""
    base = q.runs["local"][0]
    z = int(q.data["z"])
    d = q.data
    for k in RULES:
        new = q.runs[k][0]
        if new != base:
            novel = k in {"copy", "reverse", "swapped"} and not tab.contains([z, new])
            print(
                q.book,
                d["row"],
                d["p"],
                d["mode"],
                k,
                d["a"],
                d["b"],
                z,
                d["d"],
                q.gap[0],
                q.gap[-1],
                base,
                new,
                int(q.valid),
                int(q.exact(k, 1)),
                int(q.exact("local", 1)),
                int(novel),
                d["xz"],
                sep="\t",
                file=f,
            )


def requests(panel: str) -> Iterator[Trial]:
    """Iterate the retained books in digest order."""
    folder = DEST / panel
    expected = {
        name: (int(m), int(v))
        for name, _, m, v in (
            s.split()
            for s in (folder / "requests.tsv").read_text(encoding="utf-8").splitlines()
        )
    }
    if list(expected) != group(panel):
        raise ValueError("Incomplete prediction file")
    tab = Index(HERE)
    for name in keep(panel):
        doc = document(tab, name)
        observed: Counter[str] = Counter()
        with (folder / (name + ".tsv")).open(encoding="utf-8") as f:
            for row in csv.DictReader(f, delimiter="\t"):
                observed[row["mode"]] += 1
                yield trial(doc, row)
        if (observed["made"], observed["visible"]) != expected[name]:
            raise ValueError("Incomplete measured book")


def evaluate(panel: str) -> None:
    """Save each comparison on the same submitted positions."""
    directory = DEST / panel
    tab = Index(HERE)
    stats: dict[tuple[str, str], Tally] = defaultdict(Tally)
    first: Counter[str] = Counter()
    with (directory / "moves.tsv").open("w", encoding="utf-8") as f:
        print(
            "book",
            "row",
            "p",
            "mode",
            "method",
            "a",
            "b",
            "z",
            "d",
            "start",
            "end",
            "local",
            "new",
            "valid",
            "won",
            "lost",
            "novel",
            "xz",
            sep="\t",
            file=f,
        )
        for q in requests(panel):
            for tag in q.eligible():
                for name in RULES:
                    stats[(tag, name)].add(q, name)
            if q.data["mode"] == "made":
                veto(q, first)
            alterations(q, f, tab)
    print(dict(first))
    with (directory / "first.tsv").open("w", encoding="utf-8") as f:
        print(*first.keys(), sep="\t", file=f)
        print(*first.values(), sep="\t", file=f)
    with (directory / "rates.tsv").open("w", encoding="utf-8") as f:
        print(
            "group",
            "method",
            "n",
            "valid",
            "changed",
            "gained",
            "lost",
            "one",
            "two",
            "three",
            "five",
            sep="\t",
            file=f,
        )
        for (tag, rule), t in sorted(stats.items()):
            print(tag, rule, *t.fields(), sep="\t", file=f)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=("dev", "next", "later"))
    evaluate(parser.parse_args().panel)
