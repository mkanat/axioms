"""Measure complete drafts. This pass first sees the withheld prose."""

from __future__ import annotations

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import mapped
from ai.training.prose.free.continue_text import writers
from ai.training.prose.free.metrics import LIMIT, Result, measure, reference
from ai.training.prose.free.sample import GROUPS, read
from ai.training.prose.run import home

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.prose.free.sample import Opening
    from ai.training.prose.live.names import Words

PAIRS = (
    ("combined1", "literal1"),
    ("combined6", "literal6"),
    ("combined1", "history1"),
    ("combined6", "history6"),
    ("combined6", "alone6"),
    ("combined6", "combined1"),
    ("combined6", "whole1"),
    ("combined1", "column6"),
    ("combined6", "column6"),
    ("combined1", "whole1"),
    ("literal1", "one1"),
    ("literal6", "one6"),
)

QUESTIONS = (
    "next",
    "through6",
    "correct6",
    "correct12",
    "correct24",
    "correct36",
    "through",
    "end_at_target",
    "six_repeated",
    "period",
    "period_at_cap",
    "supplied",
    "abstain",
)
type Tally = Counter[str]
type Panels = dict[tuple[str, ...], Tally]


def load(folder: Path, tag: str) -> Iterator[tuple[int, Result]]:
    """Read only the written tokens and observed stopping reason."""
    with (folder / f"{tag}.tsv").open(encoding="ascii") as f:
        for line in f:
            n, stop, text = line.rstrip("\n").split("\t")
            seq = tuple(map(int, text.split()))
            if (
                not all(seq)
                or len(seq) > LIMIT
                or stop not in {"End", "limit", "abstain"}
                or ((len(seq) == LIMIT) != (stop == "limit"))
            ):
                raise ValueError("Invalid result")
            yield int(n), Result(seq, stop)


def write(table: Panels, path: Path, fields: tuple[str, ...]) -> None:
    """Publish even zero numerators with their denominators."""
    keys = list(next(iter(table.values())))
    with path.open("w", newline="", encoding="utf-8") as f:
        out = csv.writer(f, delimiter="\t", lineterminator="\n")
        out.writerow([*fields, *keys])
        for row, c in sorted(table.items()):
            if c.keys() != set(keys):
                raise ValueError("Missing count")
            out.writerow([*row, *(c[k] for k in keys)])


def paired(old: Tally, new: Tally, before: Result, after: Result) -> Tally:
    """Return the paired directions of change on this one opening."""
    same = before.first() == after.first()
    out = Counter(
        {
            "n": 1,
            "different": int(before != after),
            "same_first_six": int(same),
            "changed_later": int(same and before != after),
            "more_correct": int(new["real_correct"] > old["real_correct"]),
            "less_correct": int(new["real_correct"] < old["real_correct"]),
            "longer": int(new["words"] > old["words"]),
            "shorter": int(new["words"] < old["words"]),
        }
    )
    for k in QUESTIONS:
        out["added_" + k] = int(new[k] > old[k])
        out["lost_" + k] = int(new[k] < old[k])
    return out


def check(folder: Path) -> None:
    """Reject an altered input or draft."""
    for line in (folder / "issued.sha256").read_text(encoding="utf-8").splitlines():
        expected, path = line.split("  ", 1)
        p = Path(path)
        if folder != p.parent:
            raise ValueError("Different run")
        with p.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                raise ValueError(p)


class Score:
    """Compare on the same support, naming every answer independently."""

    def __init__(self, base: Path, split: str) -> None:
        """Read the exposure check and the entire author reference."""
        data = base / "prose" / split
        self.starts = memoryview(mapped(data / "starts")).cast("I")
        self.words = memoryview(mapped(data / "text")).cast("I")
        self.pages = memoryview(mapped(data / "pages")).cast("I")
        self.overlap = memoryview(
            mapped(data.parent / "overlap" / f"{split}.rows")
        ).cast("I")
        self.known = (data.parent / "train" / "letters").stat().st_size
        self.tables: Panels = defaultdict(Counter)
        self.comparisons: Panels = defaultdict(Counter)

    def observe(self, sample: str, q: Opening, results: dict[str, Result]) -> None:
        """Measure the same events on original prose and generated continuations."""
        r = q.row
        start = self.starts[r]
        p = start + q.cut
        source = tuple(self.words[start:p])
        seen: set[Words] = set()
        i = r
        while True:
            row = (
                source
                if i == r
                else tuple(self.words[self.starts[i] : self.starts[i + 1] - 1])
            )
            seen.update(row[j : j + 6] for j in range(len(row) - 5))
            if not i or self.pages[i - 1] != q.page:
                break
            i -= 1
        goal = reference(tuple(self.words[p : min(self.starts[r + 1] - 1, p + LIMIT)]))
        results["author"] = goal
        scopes = ["all", "first" if i == r else "later"]
        if not any(self.overlap[2 * r : 2 * r + 2]):
            scopes.append("clear")
        if max(source) >= self.known:
            scopes.append("unseen")
        values = {
            k: Counter(measure(goal, d, seen, source[-6:])) for k, d in results.items()
        }
        for scope in scopes:
            for k, c in values.items():
                self.tables[(sample, scope, k)].update(c)
        for a, b in PAIRS:
            diff = paired(values[b], values[a], results[b], results[a])
            for scope in scopes:
                self.comparisons[(sample, scope, a, b)].update(diff)
            if results[a].first() == results[b].first() and len(results[a].words) >= 6:
                self.comparisons[(sample, "same_six", a, b)].update(diff)

    def run(self, folder: Path, tags: Iterable[str]) -> None:
        """Check ledger order before comparing."""
        check(folder)
        rows = {k: load(folder, k) for k in tags}
        for q in read(folder / "openings.tsv"):
            out = {}
            for tag, it in rows.items():
                n, d = next(it)
                if n != q.n:
                    raise ValueError("Different request")
                out[tag] = d
            self.observe(folder.name, q, out)
        if any(next(it, None) is not None for it in rows.values()):
            raise ValueError("Surplus continuations")


def score(split: str, *, pilot: bool) -> None:
    """Score all three samples separately."""
    base = home(pilot=pilot)
    folder = base / "prose" / "free" / split
    task = Score(base, split)
    for group in GROUPS:
        task.run(folder / group, (w.name for w in writers(pilot=pilot)))
    write(task.tables, folder / "outcomes.tsv", ("sample", "scope", "method"))
    write(
        task.comparisons, folder / "pairs.tsv", ("sample", "scope", "method", "prior")
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Use dev only for pilot")
    score(args.split, pilot=args.pilot)
