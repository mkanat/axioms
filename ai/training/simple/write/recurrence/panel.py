"""Make two independent readings and score them without seeing methods on the sheets."""

from __future__ import annotations

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.write.recurrence.run import OUT, invented
from ai.training.simple.write.score import validate

if TYPE_CHECKING:
    from pathlib import Path

METHODS = ("copy", "paired", "insert", "guard", "restore_guard", "author")
READERS = ("A", "B")
QUESTIONS = ("fits", "supported", "detail", "repeat", "useful")
type Score = tuple[int, int, int, int]
type Owner = tuple[int, str]


class Candidate(NamedTuple):
    """A distinct visible answer to one prompt, with all labels omitted."""

    source: str
    opening: str
    words: str
    status: str


def options() -> dict[Owner, Candidate]:
    """Check all required answers and keep identical visible replies together."""
    validate(OUT / "invented")
    prompts = invented()
    proposed: dict[Owner, Candidate] = {}
    for j, q in enumerate(prompts):
        stop = "end" if len(q.ending) < 36 else "cut"
        proposed[(j, "author")] = Candidate(
            " ".join(q.source), " ".join(q.prefix), " ".join(q.ending[:36]), stop
        )
    with (OUT / "invented.free.tsv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            m = row["method"]
            if m not in METHODS:
                continue
            j = int(row["page"])
            q = prompts[j]
            status = "end" if row["stop"] == "end" else "cut"
            if (j, m) in proposed or int(row["cut"]) != len(q.prefix):
                raise ValueError("Unexpected prompt")
            proposed[(j, m)] = Candidate(
                " ".join(q.source), " ".join(q.prefix), row["words"], status
            )
    if len(proposed) != len(prompts) * len(METHODS):
        raise ValueError("Unexpected panel size")
    return proposed


def sheet(
    reader: str, items: dict[Owner, Candidate]
) -> tuple[str, dict[Candidate, str]]:
    """Change display order and opaque IDs between the two readers."""

    def order(entry: tuple[str, ...]) -> str:
        return hashlib.sha256((reader + "\0" + "\t".join(entry)).encode()).hexdigest()

    groups: defaultdict[tuple[str, str], set[Candidate]] = defaultdict(set)
    for c in items.values():
        if c.words or c.status != "cut":
            groups[(c.source, c.opening)].add(c)
    names: dict[Candidate, str] = {}
    lines = []
    for j, p in enumerate(sorted(groups, key=order), 1):
        source, opening = p
        lines.extend((f"Question {j}", f"Source   {source}", f"Opening  {opening}"))
        for c in sorted(groups[p], key=order):
            name = f"{reader}{len(names) + 1:03d}"
            names[c] = name
            lines.append(f"{name} {c.status:3}  {c.words}")
        lines.append("")
    return "\n".join(lines), names


def ballots(file: Path, display: dict[Candidate, str]) -> dict[Candidate, Score]:
    """Reject missing decisions, invalid ratings and duplicate IDs."""
    supplied: dict[str, Score] = {}
    for row in file.read_text(encoding="utf-8").splitlines():
        name, values = row.split()
        if name in supplied or len(values) != 4 or set(values) - set("01"):
            raise ValueError(f"Invalid rating {name}")
        a, b, c, d = map(int, values)
        supplied[name] = (a, b, c, d)
    if set(supplied) != set(display.values()):
        raise ValueError("Missing or excess ballots")
    return {c: supplied[n] for c, n in display.items()}


def combine(v: Score) -> tuple[int, ...]:
    """Require all three positives and no needless repetition for usefulness."""
    return (*v, int(v == (1, 1, 1, 0)))


def report(
    items: dict[Owner, Candidate], ratings: list[dict[Candidate, Score]]
) -> None:
    """Count each requested comparison, reusing ballots on identical answers."""
    prompts = invented()
    table: defaultdict[tuple[str, str, str], Counter[str]] = defaultdict(Counter)
    with (OUT / "ratings.tsv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(("panel", "case", "method", "A", "B"))
        for (j, m), entry in sorted(items.items()):
            sample = prompts[j]
            first, second = (r.get(entry, (0, 0, 0, 0)) for r in ratings)
            writer.writerow(
                (
                    sample.panel,
                    sample.i,
                    m,
                    "".join(map(str, first)),
                    "".join(map(str, second)),
                )
            )
            for kind, a, b in zip(
                QUESTIONS, combine(first), combine(second), strict=True
            ):
                for group in ("all", sample.panel):
                    t = table[(group, m, kind)]
                    t["n"] += 1
                    t["A"] += a
                    t["B"] += b
                    t["both"] += a and b
                    t["disagree"] += a != b
    with (OUT / "reader.tsv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        cols = ("n", "A", "B", "both", "disagree")
        writer.writerow(("group", "method", "measure", *cols))
        for label, count in sorted(table.items()):
            writer.writerow((*label, *(count[k] for k in cols)))


def main() -> None:
    """Create blind prompts first. Score only when both readers have finished."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("sheets", "report"))
    args = parser.parse_args()
    items = options()
    readings = []
    for reader in READERS:
        contents, header = sheet(reader, items)
        page = OUT / f"{reader}.txt"
        if args.mode == "sheets":
            page.write_text(contents, encoding="utf-8")
            print(reader, len(header), "distinct replies")
        else:
            if page.read_text(encoding="utf-8") != contents:
                raise ValueError("Altered panel")
            readings.append(ballots(OUT / f"{reader}.answers.tsv", header))
    if args.mode == "report":
        report(items, readings)


if __name__ == "__main__":
    main()
