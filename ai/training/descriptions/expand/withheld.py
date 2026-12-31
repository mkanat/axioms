"""Remove every spelling in turn from the initial column before choosing boundaries."""

from __future__ import annotations

import argparse
import csv
import hashlib
import subprocess
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory

from ai.training.descriptions.expand import cards, inputs, judge, run, seat, statements

# A SHA-256 first byte below 51 initializes the original development mask.
FOLDS = 5
METHODS = ("common", "suffix", "one_letter", "start", "aside", "mirror")


def fold(word: str) -> int:
    """Reserve the spelling in exactly one assignment, independent of language."""
    return min(FOLDS - 1, hashlib.sha256(word.encode()).digest()[0] // 51)


def prepare(source: Path, root: Path) -> None:
    """Recompute boundaries after removing the first-column spellings."""
    binary = run.build("seams", root)
    with (source / "words").open(encoding="utf-8") as f:
        parts = bytes(fold(w.rstrip("\n")) for w in f)
    with TemporaryDirectory(dir=root) as name:
        temp = Path(name)
        for j in range(1, FOLDS):
            token = temp / "omit"
            token.write_bytes(parts.translate(bytes(int(i == j) for i in range(256))))
            subprocess.run(
                [binary, source, temp / "closed", temp / "broad", token], check=True
            )
            for base in ("broad", "closed"):
                (temp / base).replace(root / f"{base}_{j}")


def issue(source: Path, root: Path, folder: Path, base: str) -> None:
    """Ask for the connector immediately before the description, one pass per fold."""
    labels = cards.vocabulary(source, folder)
    data: dict[int, tuple[int, ...]] = {}
    for j in range(FOLDS):
        suffix = "_masked" if not j else f"_{j}"
        table = seat.Endings()
        filename = "broad" if base == "width_modal" else base
        if base == "width_modal":
            closed = seat.read(root / ("closed" + suffix))
            width = Counter(len(r.seat.left) for r in closed).most_common(1)[0][0]
        else:
            width = 0
        for row in seat.read(root / (filename + suffix)):
            if width and (row.name != 2 or len(row.seat.left) != width):
                continue
            word = labels[row.topic[0]]
            if fold(word) == j:
                raise ValueError("A withheld word survived in the initial column")
            table.add(row, word)
        for i, d, _ in cards.requests(folder / "input"):
            word = labels[d[0]]
            if fold(word) == j:
                if i in data:
                    raise ValueError("Two assignments")
                choices, (_, _, length, seen) = table.choose(d, word)
                if seen:
                    raise ValueError("Direct evidence from a held spelling")
                data[i] = j, length, *(choices[m].left[-1] for m in METHODS)
        print(
            folder,
            base,
            "held",
            j,
            table.pages.total(),
            "training",
            len(data),
            "issued",
            flush=True,
        )
        del table
    with (folder / (base + ".blind")).open("w", encoding="utf-8") as out:
        for i, d, _ in cards.requests(folder / "input"):
            f, n, *ids = data[i]
            print(i, labels[d[0]], f, n, *(labels[k] for k in ids), sep="\t", file=out)


@dataclass(slots=True)
class Totals:
    """Keep matched comparisons per article and per initial spelling."""

    arrivals: Counter[str] = field(default_factory=Counter)
    hits: Counter[str] = field(default_factory=Counter)
    changes: Counter[str] = field(default_factory=Counter)
    improved: int = 0
    lost: int = 0
    differs: int = 0

    def record(self, word: str, prediction: str, other: str, truth: str) -> None:
        """Count a spelling once per article with an observed placement."""
        correct, before = prediction == truth, other == truth
        self.arrivals[word] += 1
        self.hits[word] += correct
        self.changes[word] += correct - before
        self.improved += correct and not before
        self.lost += before and not correct
        self.differs += prediction != other

    def cells(self) -> tuple[int | float, ...]:
        """Average within a spelling first, then equally across spellings."""
        return (
            self.arrivals.total(),
            self.hits.total(),
            self.differs,
            self.improved,
            self.lost,
            len(self.arrivals),
            sum(v > 0 for v in self.changes.values()),
            sum(v < 0 for v in self.changes.values()),
            mean(self.hits[w] / n for w, n in self.arrivals.items()),
            mean(self.changes[w] / n for w, n in self.arrivals.items()),
        )


def assess(part: str, folder: Path, base: str, *, pilot: bool) -> None:
    """Keep an article if its complete description occurs in the paragraph."""
    data: dict[tuple[str, str, str], Totals] = defaultdict(Totals)
    with (folder / (base + ".blind")).open(encoding="utf-8") as stream:
        articles = judge.articles(part, 2, pilot=pilot)
        for i, (article, line) in enumerate(zip(articles, stream, strict=True)):
            index, head, j, length, *terms = line.rstrip("\n").split("\t")
            if int(index) != i or head != article.d[0] or fold(head) != int(j):
                raise ValueError("Misaligned blind reply")
            cut = statements.placement(article.d, article.body[2:])
            if cut:
                target = article.body[cut + 1]
                groups = ["all", f"held_{j}"]
                if article.name == article.body[:2]:
                    groups.append("name")
                groups.append("available" if int(length) else "no_initial")
                options = dict(zip(METHODS, terms, strict=True))
                for key in groups:
                    for a, b in (
                        ("suffix", "common"),
                        ("start", "suffix"),
                        ("one_letter", "suffix"),
                        ("start", "one_letter"),
                        ("start", "aside"),
                        ("start", "mirror"),
                        ("aside", "suffix"),
                        ("mirror", "suffix"),
                        ("one_letter", "common"),
                    ):
                        data[(key, a, b)].record(head, options[a], options[b], target)
    with (folder / (base + ".held.tsv")).open("w", encoding="ascii", newline="") as out:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        writer.writerow(
            (
                "group",
                "method",
                "versus",
                "placed",
                "left",
                "differs",
                "up",
                "down",
                "heads",
                "more",
                "less",
                "macro",
                "macro_change",
            )
        )
        for key, result in sorted(data.items()):
            writer.writerow((*key, *result.cells()))


def main() -> None:
    """Run preparation and writing before reading any target positions."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("prepare", "dev", "test"))
    parser.add_argument(
        "--base", choices=("closed", "broad", "width_modal"), default="broad"
    )
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.part == "test":
        parser.error("Pilot uses only development")
    root = inputs.work(pilot=args.pilot)
    source = inputs.index(pilot=args.pilot)
    if args.part == "prepare":
        prepare(source, root)
    else:
        folder = root / args.part / "2"
        issue(source, root, folder, args.base)
        assess(args.part, folder, args.base, pilot=args.pilot)


if __name__ == "__main__":
    main()
