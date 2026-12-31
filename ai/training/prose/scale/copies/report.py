"""Compare repeat exposure, new article labels and genuine added observations."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from dataclasses import astuple, dataclass, fields
from typing import TYPE_CHECKING

from ai.training.prose.free.sample import read
from ai.training.prose.run import home
from ai.training.prose.scale.build import checked
from ai.training.prose.scale.copies.invariants import BOTH, cap, verify
from ai.training.prose.scale.copies.prepare import ARMS, FACTORS, SMALL, root
from ai.training.prose.scale.copies.run import METHODS, rows
from ai.training.prose.scale.draw import publish
from ai.training.prose.scale.shared import sample
from ai.training.prose.scale.write import ledger
from ai.training.prose.scale.write.choices import DIRECT
from ai.training.prose.scale.write.observations import Author

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.free.metrics import Result
    from ai.training.prose.live.names import Words
    from ai.training.prose.scale.copies.invariants import Observations
    from ai.training.prose.scale.write.observations import Query

REAL = tuple(m for m in METHODS if m in DIRECT)
type Key = tuple[str, str, str, str, str]


@dataclass(slots=True)
class Tally:
    """One opening per article with exact replies through the first End."""

    articles: int = 0
    changes: int = 0
    changes_next: int = 0
    before_next: int = 0
    gained_next: int = 0
    lost_next: int = 0
    before_through: int = 0
    gained_through: int = 0
    lost_through: int = 0
    sixes: int = 0
    changes_six: int = 0
    before_six: int = 0
    gained_six: int = 0
    lost_six: int = 0

    def add(self, goal: Words, before: Words, after: Words) -> None:
        """Compare the same observation through a possible early End."""
        changed = before != after
        real = len(goal) == 6 and goal[-1] != 0
        earlier = before == goal
        later = after == goal
        first = goal[0]
        b = before[0] if before else -1
        a = after[0] if after else -1
        self.articles += 1
        self.changes += changed
        self.changes_next += b != a
        self.before_next += b == first
        self.gained_next += a == first and b != first
        self.lost_next += a != first and b == first
        self.before_through += earlier
        self.gained_through += later and not earlier
        self.lost_through += earlier and not later
        self.sixes += real
        self.changes_six += real and changed
        self.before_six += real and earlier
        self.gained_six += real and later and not earlier
        self.lost_six += real and earlier and not later


type Streams = dict[str, Iterator[tuple[int, Result]]]


def current(n: int, streams: Streams) -> dict[str, Words]:
    """Require sealed ordinary answers to the very same query."""
    answers = {}
    for method, source in streams.items():
        number, result = next(source)
        if number != n:
            raise ValueError(("Misordered ordinary query", n, number))
        answers[method] = result.through
    return answers


class Report:
    """Fixed comparisons, including negative controls and matched article strata."""

    def __init__(self) -> None:
        """Make missing evidence distinct from an observed zero."""
        self.pairs: dict[Key, Tally] = defaultdict(Tally)
        self.groups: dict[Key, Tally] = defaultdict(Tally)

    def compare(
        self,
        q: Query,
        tag: str,
        table: Observations,
        genuine: dict[int, dict[str, Words]],
    ) -> None:
        """Pair the changes in wording and all three scores across corpora."""
        verify(table)
        old, once = table["once"]
        if old.n != q.o.n or any(genuine[1][m] != once[m] for m in REAL):
            raise ValueError("Original ballot mismatch")
        goal = q.goal.through
        scopes = ("all", "clear") if "clear" in q.scopes else ("all",)
        for scope in scopes:
            for m in ("one", "one_col", "text", "text_col"):
                self.pairs[(tag, scope, "earliest", "once", m)].add(
                    goal, once["earliest"], once[m]
                )
            for k in FACTORS:
                shared = table[f"same{k}"][1]
                various = table[f"new{k}"][1]
                for m in METHODS:
                    self.pairs[(tag, scope, "once", f"same{k}", m)].add(
                        goal, once[m], shared[m]
                    )
                    self.pairs[(tag, scope, f"same{k}", f"new{k}", m)].add(
                        goal, shared[m], various[m]
                    )
                for m in REAL:
                    self.pairs[(tag, scope, "once", f"more{k}", m)].add(
                        goal, once[m], genuine[k][m]
                    )
                    self.pairs[(tag, scope, f"same{k}", f"more{k}", m)].add(
                        goal, shared[m], genuine[k][m]
                    )
                    self.pairs[(tag, scope, f"new{k}", f"more{k}", m)].add(
                        goal, various[m], genuine[k][m]
                    )
        for k in FACTORS:
            shared = table[f"same{k}"][1]
            various = table[f"new{k}"][1]
            for suffix in BOTH:
                m = "text" + suffix
                k1 = "lost_list" if cap(old, k) else "same_status"
                k2 = (
                    "changed_joint"
                    if shared["joint" + suffix] != once["joint" + suffix]
                    else "same_joint"
                )
                self.groups[(tag, str(k), m, k1, k2)].add(goal, once[m], shared[m])
                mode = table[f"same{k}"][0]
                signal = mode.column if suffix else mode.whole
                k3 = "new_permission" if signal == 17 else "no_new_permission"
                self.groups[(tag, str(k), m, "label", k3)].add(
                    goal, shared[m], various[m]
                )
                c = "confirmed" + suffix
                self.groups[(tag, str(k), c, "label", k3)].add(
                    goal, shared[c], various[c]
                )

    def panel(self, base: Path, split: str, tag: str, source: Author) -> None:
        """Include all main panel questions. Exclude the special dense sample."""
        expanded = {}
        for k in (1, *FACTORS):
            path = ledger.root(base, split) / (tag[0] + str(4096 // k))
            ledger.check(path)
            expanded[k] = {method: ledger.decisions(path, method) for method in REAL}
        answers = {arm: rows(root(base) / split / f"{tag}.{arm}") for arm in ARMS}
        for opening in read(sample(base, split)):
            q = source.annotate(opening, "main")
            table = {arm: next(f) for arm, f in answers.items()}
            actual = {k: current(opening.n, f) for k, f in expanded.items()}
            self.compare(q, tag, table, actual)
        if any(next(f, None) for f in answers.values()) or any(
            next(f, None) for files in expanded.values() for f in files.values()
        ):
            raise ValueError("Surplus replies")


def save(out: Path, cols: Key, results: dict[Key, Tally]) -> None:
    """Preserve counts, including both directions and the full comparison population."""
    with out.open("w", encoding="ascii", newline="") as f:
        rows_out = csv.writer(f, delimiter="\t", lineterminator="\n")
        rows_out.writerow([*cols, *(v.name for v in fields(Tally))])
        for key, counts in sorted(results.items()):
            rows_out.writerow((*key, *astuple(counts)))


def run(base: Path, split: str) -> None:
    """Read author words only once the ledgers of both kinds are sealed."""
    path = root(base) / split
    files = sorted(path / f"{t}.{k}" for t in SMALL for k in ARMS)
    checked(path / "issued.sha256", files)
    results = Report()
    source = Author(base, split)
    for tag in SMALL:
        results.panel(base, split, tag, source)
        print(tag, "checked", flush=True)
    target = path / "results"
    target.mkdir(exist_ok=True)
    temp = path / ".scores"
    temp.mkdir(exist_ok=True)
    save(
        temp / "pairs.tsv",
        ("source", "scope", "before", "after", "method"),
        results.pairs,
    )
    save(
        temp / "causes.tsv",
        ("source", "factor", "method", "comparison", "setting"),
        results.groups,
    )
    publish([temp / "pairs.tsv", temp / "causes.tsv"], target)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("split", choices=("dev", "test"))
    p.add_argument("--pilot", action="store_true")
    args = p.parse_args()
    if args.pilot and args.split == "test":
        p.error("No pilot test")
    run(home(pilot=args.pilot), args.split)
