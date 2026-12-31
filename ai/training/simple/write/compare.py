"""Check writer differences under inferred, shifted and competing article pairs."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from dataclasses import dataclass
from math import sqrt
from typing import TYPE_CHECKING

from ai.training.simple.write.decisions import Ledger
from ai.training.simple.write.prepare import SOURCE, SPLITS, WORK
from ai.training.simple.write.run import label, path

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.simple.write.decisions import Article

METHODS = ("copy", "target", "base", "paired")
MEASURES = ("next", "six", "through")
type Pages = dict[int, dict[str, bytes]]


def answers(a: Article, method: str) -> bytes:
    """Retain next, six real, and through an earlier End as separate bits."""
    outcomes = bytearray()
    seq = a.answers(method)
    for cut in range(1, len(a.text) + 1):
        left = len(a.text) - cut
        goal = a.text[cut : cut + 6]
        first = seq[cut] == (goal[0] if goal else 0)
        if method == "copy":
            u, b = a.trace[cut][:2]
            i = u + cut - b
            complete = a.source[i : i + 6] == goal
        elif left < 6:
            complete = seq[cut:] == (*goal, 0)
        else:
            complete = seq[cut : cut + 6] == goal
        outcomes.append(int(first) + 2 * (complete and left >= 6) + 4 * complete)
    return bytes(outcomes)


def pages(part: str, group: str = "ordinary") -> Pages:
    """Score one writer with its own training vocabulary."""
    data = Ledger(WORK / label(part, group), WORK / f"{part}.questions")
    table = {a.page: {m: answers(a, m) for m in METHODS} for a in data}
    with path(data.prefix, "effects.tsv").open(encoding="utf-8") as f:
        expected = {
            (r["method"], r["question"]): (int(r["n"]), int(r["hits"]))
            for r in csv.DictReader(f, delimiter="\t")
            if r["group"] == "all" and r["comparison"] == "base"
        }
    for m in METHODS:
        for k, name in enumerate(MEASURES):
            total = sum(eligible(a[m], name) for a in table.values())
            hits = sum(bool(x & (1 << k)) for a in table.values() for x in a[m])
            if (total, hits) != expected.get((m, name), (0, 0)):
                raise ValueError(
                    f"Incorrect eligibility or score at {part}/{group}/{m}/{name}"
                )
    return table


def eligible(x: bytes, metric: str) -> int:
    """Count nonempty openings including End, or only those with six real Masses left."""
    return max(0, len(x) - 6) if metric == "six" else len(x)


@dataclass(slots=True)
class Estimate:
    """Accumulate paired differences at the article level."""

    n: int = 0
    old: int = 0
    hits: int = 0
    gain: int = 0
    loss: int = 0
    articles: int = 0
    up: int = 0
    down: int = 0
    xx: int = 0
    xy: int = 0
    yy: int = 0

    def add(self, x: bytes, y: bytes, metric: str) -> None:
        """Leave six unusable late positions out of that comparison."""
        if len(x) != len(y):
            raise ValueError("Different reference lengths")
        size = eligible(x, metric)
        if size <= 0:
            return
        mask = 1 << MEASURES.index(metric)
        diff = 0
        for i in range(size):
            new = bool(x[i] & mask)
            old = bool(y[i] & mask)
            self.hits += new
            self.old += old
            self.gain += new and not old
            self.loss += old and not new
            diff += int(new) - int(old)
        self.n += size
        self.articles += 1
        self.up += diff > 0
        self.down += diff < 0
        self.xx += size * size
        self.xy += size * diff
        self.yy += diff * diff

    def se(self) -> str:
        """Use one independent unit per subject for this descriptive error."""
        if self.articles < 2:
            return ""
        delta = (self.hits - self.old) / self.n
        variance = max(0.0, self.yy - 2 * delta * self.xy + delta * delta * self.xx)
        error = sqrt(variance * self.articles / (self.articles - 1)) / self.n
        return f"{100 * error:.7f}"


class Study:
    """Each comparison uses the very same target openings."""

    def __init__(self) -> None:
        """Set aside different subsets of subjects."""
        self.table: defaultdict[tuple[str, str, str, str, str], Estimate] = defaultdict(
            Estimate
        )

    def compare(
        self, group: str, a: str, b: str, x: dict[str, bytes], y: dict[str, bytes]
    ) -> None:
        """Never compare two noncorresponding target articles."""
        for m in METHODS:
            for q in MEASURES:
                self.table[(group, a, b, m, q)].add(x[m], y[m], q)

    def save(self, file: Path) -> None:
        """Report wins and losses separately."""
        with file.open("w", encoding="utf-8", newline="") as f:
            out = csv.writer(f, delimiter="\t", lineterminator="\n")
            out.writerow(
                (
                    "group",
                    "left",
                    "right",
                    "method",
                    "metric",
                    "n",
                    "other",
                    "hits",
                    "gain",
                    "loss",
                    "pages",
                    "up",
                    "down",
                    "cluster_se",
                )
            )
            for k, t in sorted(self.table.items()):
                out.writerow(
                    (
                        *k,
                        t.n,
                        t.old,
                        t.hits,
                        t.gain,
                        t.loss,
                        t.articles,
                        t.up,
                        t.down,
                        t.se(),
                    )
                )
        print(file)


def train(split: str) -> None:
    """Contrast detected pairs with the original pairs on the same English subset."""
    study = Study()
    full = pages(split)
    strict: Pages = {}
    for a, b in (
        ("strict", "matched"),
        ("sequence", "verified"),
        ("hidden", "kept"),
        ("ordinary", "shift"),
    ):
        found = full if a == "ordinary" else pages(split, a)
        if a == "strict":
            strict = found
        control = pages(split, b)
        if not found.keys() == control.keys() == full.keys():
            raise ValueError("Different evaluation articles")
        for i, x in found.items():
            study.compare("all", a, b, x, control[i])
            if a == "sequence":
                study.compare("all", a, "strict", x, strict[i])
            if a != "ordinary":
                study.compare("all", a, "ordinary", x, full[i])
                study.compare("all", b, "ordinary", control[i], full[i])
    study.save(path(WORK / split, "pairings.tsv"))


def panels(split: str) -> Iterator[tuple[int, tuple[str, ...]]]:
    """Keep the rival length, list flags and pair recognition outside generation."""
    file = SOURCE / "align" / split / "rivals" / "judged.tsv"
    marks = (
        (SOURCE / "different" / f"{split}.rival.en.marks")
        .read_text(encoding="utf-8")
        .splitlines()
    )
    with file.open(encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            if row["from"] != "simple" or row["projection"] != "visible":
                continue
            i = int(row["row"])
            tags = [
                "all",
                {"-1": "favors_rival", "0": "tie", "1": "favors_subject"}[
                    row["places"]
                ],
            ]
            if marks[i] == "0" and "no_lists" in row["groups"].split(","):
                tags.append("unmarked_candidates")
            if marks[i] == "1":
                tags.append("rival_marked")
            yield i, tuple(tags)


def rivals(split: str) -> None:
    """Compare same-subject and same-title ordinary material as writing prompts."""
    known = pages("different-" + split)
    other = pages("rival-" + split)
    study = Study()
    for i, groups in panels(split):
        x = known[i]
        y = other.pop(i)
        if x["target"] != y["target"]:
            raise ValueError("Target-only answers changed")
        for tag in groups:
            study.compare(tag, "aligned", "rival", x, y)
    if other:
        raise ValueError("Missing rival metadata")
    study.save(path(WORK / split, "rivals.tsv"))


def main() -> None:
    """Compare a released partition with the specified intervention."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=("paired", "rivals"))
    parser.add_argument("split", choices=SPLITS)
    args = parser.parse_args()
    if args.kind == "rivals":
        rivals(args.split)
    else:
        train(args.split)


if __name__ == "__main__":
    main()
