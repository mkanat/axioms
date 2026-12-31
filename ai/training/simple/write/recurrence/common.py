"""Compare two equally long portions, retaining zero overlap and completed 36s."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.write.prepare import PARTS
from ai.training.simple.write.recurrence.long import drafts, prompts, repeats
from ai.training.simple.write.recurrence.run import HERE, OUT
from ai.training.simple.write.run import path
from ai.training.simple.write.score import validate

if TYPE_CHECKING:
    from collections.abc import Iterator, Mapping

    from ai.training.simple.write.recurrence.run import Prompt, Text

type Counts = dict[tuple[str, str, str, str], Counter[str]]
FIELDS = ("n", "common", "paired", "method", "removed", "added")
type Group = dict[str, str]


class Facts(NamedTuple):
    """Flags per continuation, always on exactly the chosen number of positions."""

    outside: bool
    outside_letter: bool
    outside_number: bool
    repeat: bool
    introduced: bool
    introduced_letter: bool


def flags(q: Prompt, draft: Text) -> Facts:
    """Inspect a supplied portion, keeping unseen and correctly introduced words apart."""
    given = set(q.source + q.prefix)
    missing = set(draft).difference(given, q.ending)
    new = letters = False
    for wanted, chosen in zip(q.ending, draft, strict=False):
        if wanted != chosen:
            break
        if chosen not in given:
            new = True
            letters |= chosen.isalpha()
    return Facts(
        bool(missing),
        any(w.isalpha() for w in missing),
        any(w.isdecimal() for w in missing),
        repeats(draft, 6),
        new,
        letters,
    )


def inspect(totals: Counts, q: Prompt, replies: Mapping[str, Text]) -> None:
    """Keep moments of agreement and disagreement in both directions."""
    original = replies["paired"]
    for m, answer in replies.items():
        k = min(len(original), len(answer))
        x, y = flags(q, original[:k]), flags(q, answer[:k])
        for key, before, after in zip(Facts._fields, x, y, strict=True):
            for subset in ("all", "full") if k == 36 else ("all",):
                t = totals[(q.panel, m, subset, key)]
                t["n"] += 1
                t["common"] += k
                t["paired"] += before
                t["method"] += after
                t["removed"] += before and not after
                t["added"] += after and not before


def reference(part: str) -> Iterator[Group]:
    """Load small signed-off totals for checking the untruncated paired answers."""
    with path(OUT / part, "long.tsv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["method"] == "paired":
                yield r


def check(totals: Counts, r: Group) -> None:
    """Check all original placements in the paired-versus-paired comparison."""
    for metric, name in (
        ("outside", "outside_cases"),
        ("outside_number", "outside_number"),
        ("repeat", "repeat"),
    ):
        t = totals[(r["group"], "paired", "all", metric)]
        actual = tuple(t[k] for k in FIELDS)
        expected = int(r["n"]), int(r["words"]), int(r[name]), int(r[name]), 0, 0
        if actual != expected:
            raise ValueError(f"Inconsistent total for {metric}")


def report(part: str) -> None:
    """Check newly derived outcomes against all primary comparison counts."""
    root = OUT / part
    validate(root)
    stream = drafts(path(root, "free.tsv"))
    methods = path(root, "labels").read_text(encoding="utf-8").split()
    totals: defaultdict[tuple[str, str, str, str], Counter[str]] = defaultdict(Counter)
    for q in prompts(part):
        replies = {}
        for m in methods:
            packet = next(stream)
            if packet[:3] != (q.i, len(q.prefix), m):
                raise ValueError("Misordered replies")
            replies[m] = packet[3].words
        inspect(totals, q, replies)
    if next(stream, None):
        raise ValueError("Unexpected reply")
    for row in reference(part):
        check(totals, row)
    location = HERE / "common"
    location.mkdir(exist_ok=True)
    file = location / f"{part}.tsv"
    with file.open("w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, delimiter="\t", lineterminator="\n")
        out.writerow(("cut", "rule", "subset", "measure", *FIELDS))
        for key, counts in sorted(totals.items()):
            out.writerow((*key, *(counts[k] for k in FIELDS)))
    print(file)


def main() -> None:
    """Use one released cohort at a time."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parts", nargs="+", choices=PARTS)
    for part in parser.parse_args().parts:
        report(part)


if __name__ == "__main__":
    main()
