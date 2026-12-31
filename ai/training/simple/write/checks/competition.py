"""Count ordinary and competing evidence for the same two placements."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.simple.write.checks.replay import (
    MAXIMUM,
    OUT,
    SPLITS,
    Align,
    Choices,
    Claim,
    Votes,
    load,
    rows,
    save,
    stamp,
)
from ai.training.simple.write.checks.report import digest, edge_kind, write

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.simple.write.checks.replay import Key, Pair, Support, Words


DIR = OUT / "competition"
METHODS = (
    "all1",
    "all2",
    "all3",
    "rival1",
    "rival2",
    "rival3",
    "plain",
    "stop",
    "same",
    "opening",
)
CONTROLS = ("kind", "later", "left", "right")
type Tables = dict[str, Support]


def opportunities(data: Iterable[Pair]) -> set[Key]:
    """Screen potential landing votes using a cheap necessary condition."""
    pages: Counter[Key] = Counter()
    for _, s, t in data:
        found: set[Key] = set()
        index = Align(s)
        for n, u in index.walk(t):
            if n == len(t) or u + 2 >= len(s) or t[n] == s[u]:
                continue
            for d in index.posts.get(t[n], []):
                if u + 2 <= d <= u + MAXIMUM:
                    found.add((s[u], s[d - 1]))
                    found.add(("", s[d - 1]))
        pages.update(found)
    return {k for k, v in pages.items() if v >= 3}


@dataclass(slots=True)
class Evidence:
    """Update an observation count before inspecting the response."""

    positive: Votes = field(default_factory=Votes)
    reverse: int = 0
    stop: int = 0

    def add(self, pair: Pair, n: int, u: int, d: int, depth: int) -> None:
        """Require short answers to agree through End, except in the plain test."""
        _, s, t = pair
        self.positive.attempted += 1
        if len(t) == n:
            self.stop += 1
            return
        if s[d] == s[u]:
            return
        if depth == 0:
            if len(t) < n + 2:
                return
            depth = 2
        future = t[n : n + depth]
        if future == s[d : d + depth]:
            self.positive.widths[d - u] += 1
            self.positive.landings.add(s[d])
        elif future == s[u : u + depth]:
            self.reverse += 1


def requirements(label: str) -> tuple[int, ...]:
    """Match each extension to the training measurements it requires."""
    return (1, 2, 3, 0) if label == "ordinary" else (2,)


def admitted(label: str, prefix: Words, source: Words, u: int) -> bool:
    """Require longer visible alignments for two of the tests."""
    if label == "same":
        return len(prefix) >= 2 and prefix[-2:] == source[max(0, u - 2) : u]
    if label == "opening":
        return len(prefix) == u and prefix == source[:u]
    return True


class Research:
    """Work on edge pairs, or on right edges without the left spelling."""

    def __init__(self, keys: set[Key]) -> None:
        """Reserve a blank left edge for the one-sided control."""
        normal = {k: Votes() for k in keys if k[0]}
        self.lookup = Choices(normal)
        self.singles = {k[1] for k in keys if not k[0]}
        self.observed: dict[tuple[str, int], dict[Key, Evidence]] = {
            (label, depth): defaultdict(Evidence)
            for label in ("ordinary", "same", "opening", "right")
            for depth in requirements(label)
        }

    def observe(self, pair: Pair) -> None:
        """Retain only the first eligible question per article and key in each condition."""
        _, s, t = pair
        index = Align(s)
        used: dict[str, set[Key]] = defaultdict(set)
        for n, u in index.walk(t):
            if u + 2 >= len(s):
                continue
            candidates = list(self.lookup.eligible(index, u))
            self._add("ordinary", pair, (n, u), candidates, used)
            for label in ("same", "opening"):
                if candidates and admitted(label, t[:n], s, u):
                    self._add(label, pair, (n, u), candidates, used)
            stop = min(len(s) - 1, u + MAXIMUM)
            end = self.singles.intersection(s[u + 1 : stop])
            right = [
                (("", word), s.index(word, u + 1, stop) + 1)
                for word in end
                if ("", word) not in used["right"]
            ]
            self._add("right", pair, (n, u), right, used)

    def _add(
        self,
        label: str,
        pair: Pair,
        cut: tuple[int, int],
        offers: list[tuple[Key, int]],
        used: dict[str, set[Key]],
    ) -> None:
        n, u = cut
        for key, d in offers:
            if key in used[label]:
                continue
            used[label].add(key)
            for depth in requirements(label):
                self.observed[(label, depth)][key].add(pair, n, u, d, depth)

    def select(self, name: str) -> tuple[Support, dict[str, int]]:
        """Keep all exposures in the table even when the eligibility test compares just two positions."""
        label = name if name in {"same", "opening", "right"} else "ordinary"
        depth = int(name[-1]) if name[-1].isdigit() else 0 if name == "plain" else 2
        votes: Support = {}
        counts: Counter[str] = Counter()
        for key, data in self.observed[(label, depth)].items():
            yes = data.positive
            if yes.positive < 3 or len(yes.widths) < 2:
                continue
            if name.startswith("all"):
                if not yes.keep():
                    continue
            elif yes.positive <= data.reverse + (data.stop if name == "stop" else 0):
                continue
            votes[key] = yes
            counts["keys"] += 1
            counts["exposures"] += yes.attempted
            counts["positive"] += yes.positive
            counts["reverse"] += data.reverse
            counts["stops"] += data.stop
        return votes, dict(counts)


def train() -> None:
    """Retain the same-key alignment while changing the evidence of movement."""
    keys = opportunities(rows("train"))
    print(len(keys), "possible keys", flush=True)
    r = Research(keys)
    for p in rows("train"):
        r.observe(p)
    summary = {}
    for name in (*METHODS, "right"):
        votes, summary[name] = r.select(name)
        if name == "all2" and votes != load(OUT / "evidence.json"):
            raise ValueError("Original training votes differ")
        path = DIR / f"{name}.json"
        save(votes, path)
        stamp(path)
        print(name, summary[name], flush=True)
    write(DIR / "training.tsv", summary)


def right_edge(text: Words, u: int, lookup: Support) -> int:
    """Choose by the right Mass only, keeping the order of tie breaks."""
    stop = min(len(text), u + MAXIMUM + 1)
    found = [
        (-v.positive, v.attempted, d)
        for d in range(u + 2, stop)
        if (v := lookup.get(("", text[d - 1]))) is not None
    ]
    return min(found)[2] if found else u


class Advisors:
    """Intervene on the landing only after resolving the two-edge competition."""

    def __init__(self, table: Support, single: Support) -> None:
        """Choose the strongest right candidate for each left spelling even if unseen locally."""
        self.full = Choices(table)
        self.single = single
        self.lead: dict[str, str] = {}
        for x, y in sorted(
            table, key=lambda k: (-table[k].positive, table[k].attempted, k)
        ):
            self.lead.setdefault(x, y)

    def positions(self, source: Words, u: int, d: int) -> tuple[int, ...]:
        """Extract matched controls in CONTROLS order."""
        stop = min(len(source), u + MAXIMUM + 1)
        kind = edge_kind((source[d - 1],) * 2)
        same = next(
            j for j in range(u + 2, d + 1) if edge_kind((source[j - 1],) * 2) == kind
        )
        later = next(
            (j for j in range(d + 1, stop) if source[j - 1] == source[d - 1]), d
        )
        leading = self.lead[source[u]]
        best = next((j for j in range(u + 2, stop) if source[j - 1] == leading), u)
        return same, later, best, right_edge(source, u, self.single)

    def issue(self, label: str, pair: Pair) -> Iterator[tuple[Claim, tuple[int, ...]]]:
        """Apply the same restriction at presentation time and when counting examples."""
        page, s, t = pair
        for cl in self.full.issue(page, s, iter(t)):
            if admitted(label, t[: cl.cut], s, cl.u):
                yield cl, self.positions(s, cl.u, cl.d)


def proposals(split: str, *, different: bool) -> None:
    """Make one frozen ledger for all comparisons."""
    study = ("different-" if different else "") + split
    file = DIR / f"{study}.tsv"
    tables: Tables = {}
    for name in (*METHODS, "right"):
        p = DIR / f"{name}.json"
        if (
            digest(p)
            != p.with_name(p.name + ".sha256").read_text(encoding="utf-8").split()[0]
        ):
            raise ValueError(f"Changed evidence for {name}")
        tables[name] = load(p)
    advisors = {name: Advisors(tables[name], tables["right"]) for name in METHODS}
    totals: Counter[str] = Counter()
    with file.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(("method", *Claim._fields, *CONTROLS))
        for pair in rows(split, different=different):
            for label, advice in advisors.items():
                for claim, where in advice.issue(label, pair):
                    totals[label] += 1
                    writer.writerow((label, *claim, *where))
    stamp(file)
    print(study, totals)


def main() -> None:
    """Create evidence from training only or issue without comparing to the author."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("train", *SPLITS))
    parser.add_argument("--different", action="store_true")
    a = parser.parse_args()
    DIR.mkdir(parents=True, exist_ok=True)
    if a.split == "train":
        if a.different:
            parser.error("Train only on primary pairs")
        train()
    else:
        proposals(a.split, different=a.different)


if __name__ == "__main__":
    main()
