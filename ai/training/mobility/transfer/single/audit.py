"""Audit the frozen single-word experiments against Brown's supplied tokens.

Run from the repository root once encode.py and rank.cpp have produced their
outputs. This script reads the corpus and artifacts without importing the
experiment's Python implementation.
"""

from __future__ import annotations

import csv
import itertools
from array import array
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

HERE = Path(__file__).parent
BASE = Path("tmp/symbols/brown")
WORK = Path("tmp/mobility-transfer")
REPS = ("full", "near", "joint")
MODES = ("dir", "union", "balanced")
FIRST = {
    "full95": ("full", 95, 1, False),
    "near95": ("near", 95, 6, False),
    "both95": ("near", 95, 1, True),
    "deep80": ("full", 80, 101, True),
}


class Match(NamedTuple):
    """Proposed destination and the three support counts."""

    b: int
    left: int
    right: int
    shared: int


class Use(NamedTuple):
    """A held position with both original and coded tokens."""

    doc: str
    row: int
    pos: int
    text: tuple[str, ...]
    codes: tuple[int, ...]

    def digest(self) -> bytes:
        """Priority among uses in either held split."""
        return digest(f"first/{self.doc}/{self.row}/{self.pos}")

    def display(self, word: str) -> str:
        """Insert the candidate at the original position."""
        return " ".join(
            (*self.text[: self.pos], f"[[{word}]]", *self.text[self.pos + 1 :])
        )


def digest(value: str) -> bytes:
    """Return the bytes used for digest ordering."""
    return sha256(value.encode("utf-8")).digest()


def require(condition: bool, detail: object) -> None:  # ruff: ignore[boolean-type-hint-positional-argument]
    """Fail at the first inconsistent artifact."""
    if not condition:
        raise ValueError(detail)


def tsv(path: Path) -> Iterator[dict[str, str]]:
    """Read a headered tab-separated artifact."""
    with path.open(encoding="utf-8", newline="") as stream:
        yield from csv.DictReader(stream, delimiter="\t")


def ints(path: Path) -> Iterator[list[int]]:
    """Read the numeric data after its header."""
    with path.open(encoding="utf-8") as stream:
        next(stream)
        for line in stream:
            yield list(map(int, line.split()))


class Corpus:
    """Build independent indexes on the supplied training and held rows."""

    def __init__(self) -> None:
        """Verify the encoder and retain only numeric training references."""
        raw = [
            tuple(line.casefold().split())
            for line in (BASE / "train.txt").read_text().splitlines()
        ]
        frequency = Counter(word for row in raw for word in row)
        self.words = ["", *sorted(frequency, key=digest)]
        self.ids = {word: i for i, word in enumerate(self.words) if i}
        self.counts = [frequency[word] for word in self.words]
        self.alpha = [i for i, word in enumerate(self.words) if word.isalpha()]
        self.radix = len(self.words)
        self.train = [tuple(self.ids[word] for word in row) for row in raw]
        self.maxlen = max(map(len, raw))
        expected = [f"{i}\t{word}\t{frequency[word]}" for word, i in self.ids.items()]
        require(
            (WORK / "masses.tsv").read_text().splitlines() == expected, "masses.tsv"
        )
        with (WORK / "train.ids").open(encoding="utf-8") as stream:
            for i, (row, line) in enumerate(zip(raw, stream, strict=True)):
                signed = [
                    self.ids[word] if word.isalpha() else -self.ids[word]
                    for word in row
                ]
                require(list(map(int, line.split())) == signed, ("train.ids", i))

        self.edges = {
            a * self.radix + b for row in self.train for a, b in itertools.pairwise(row)
        }
        self.frames = {
            (a * self.radix + b) * self.radix + c
            for row in self.train
            for a, b, c in zip(row, row[1:], row[2:], strict=False)
        }
        raw_set = set(raw)
        self.held: dict[str, dict[int, list[Use]]] = {}
        docs_seen = set((BASE / "train.ids").read_text().splitlines())
        for split in ("dev", "test"):
            docs = (BASE / f"{split}.ids").read_text().splitlines()
            require(docs_seen.isdisjoint(docs), ("split overlap", split))
            docs_seen.update(docs)
            found: dict[int, list[Use]] = defaultdict(list)
            lines = (BASE / f"{split}.txt").read_text().splitlines()
            for row, (line, doc) in enumerate(zip(lines, docs, strict=True)):
                tokens = tuple(line.split())
                folded = tuple(word.casefold() for word in tokens)
                if not 6 <= len(tokens) <= 45 or folded in raw_set:
                    continue
                ids = tuple(self.ids.get(word, 0) for word in folded)
                for pos in range(1, len(tokens) - 1):
                    if ids[pos] and tokens[pos].isalpha():
                        found[ids[pos]].append(Use(doc, row, pos, tokens, ids))
            for uses in found.values():
                uses.sort(key=Use.digest)
            self.held[split] = found
        self.occurrences: dict[int, list[tuple[int, int]]] = {a: [] for a in self.alpha}
        for i, row in enumerate(self.train):
            for pos, a in enumerate(row):
                if a in self.occurrences:
                    self.occurrences[a].append((i, pos))
        print(
            f"Encoder: {len(self.train)} rows, {sum(self.counts)} tokens, {len(self.ids)} Masses, {len(self.alpha)} alphabetic"
        )

    def novelty(self, use: Use, b: int) -> str:
        """Check full frames and directed edges against raw training rows."""
        left = use.codes[use.pos - 1] * self.radix + b
        right = b * self.radix + use.codes[use.pos + 1]
        if left * self.radix + use.codes[use.pos + 1] in self.frames:
            return "seen"
        return str(int(left not in self.edges) + int(right not in self.edges))

    def first_use(self, split: str, a: int, b: int, *, two: bool = False) -> Use | None:
        """Find the first eligible occurrence of a fixed pair."""
        for use in self.held[split].get(a, ()):
            novelty = self.novelty(use, b)
            if novelty == "2" or (not two and novelty != "seen"):
                return use
        return None

    def supports(self, rep: str) -> dict[int, array[int]]:
        """Construct compact exact support sets from raw occurrences.

        The signed integer key is an origin times a radix plus the signed
        center-minus-origin displacement. The joint key encodes both neighbors.
        """
        width = 2 * self.maxlen + 1
        kind = "I" if max(width, self.radix) * self.radix <= 2**32 else "Q"
        rows: dict[int, array[int]] = {0: array(kind)}
        for a, uses in self.occurrences.items():
            keys: set[int] = set()
            for i, center in uses:
                row = self.train[i]
                if rep == "joint":
                    if 0 < center < len(row) - 1:
                        keys.add(row[center - 1] * self.radix + row[center + 1])
                else:
                    radius = 1 if rep == "near" else len(row)
                    for origin in range(
                        max(0, center - radius), min(len(row), center + radius + 1)
                    ):
                        if origin != center:
                            keys.add(row[origin] * width + center - origin)
            rows[a] = array(kind, keys)
        return rows


def cell_for(shared: int, left: int) -> int:
    """Apply the published inclusive upper count bounds and percentage bands."""
    count_band = bisect_left((5, 10, 25, 50, 100, 500), shared)
    percent_band = bisect_right((*range(10, 100, 10), 95), 100 * shared // left)
    return count_band * 11 + percent_band


def mix_pair(a: int, b: int) -> int:
    """Evaluate the documented mixed numeric tie order modulo 64 bits."""
    n = ((a * 2**32 + b) + 0x9E3779B97F4A7C15) % 2**64
    for shift, multiplier in ((30, 0xBF58476D1CE4E5B9), (27, 0x94D049BB133111EB)):
        n = ((n ^ (n >> shift)) * multiplier) % 2**64
    return n ^ (n >> 31)


def audit_ranks(  # ruff: ignore[too-many-arguments]
    corpus: Corpus,
    rep: str,
    support: dict[int, array[int]],
    top: dict[tuple[int, int], Match],
    anchors: set[int],
    *,
    direct_grid: dict[int, dict[int, tuple[Match, int]]],
) -> None:
    """Compare every candidate word directly against each sampled anchor."""
    ties = 0
    slots = 0
    for a in sorted(anchors):
        keys = set(support[a])
        left = len(keys)
        candidates: list[Match] = []
        groups: dict[int, list[Match]] = defaultdict(list)
        for b in corpus.alpha:
            if a != b:
                shared = len(keys.intersection(support[b]))
                if shared:
                    candidate = Match(b, left, len(support[b]), shared)
                    candidates.append(candidate)
                    groups[cell_for(shared, left)].append(candidate)
        options = (
            [(Fraction(p.shared), p) for p in candidates],
            [(Fraction(p.shared, p.left + p.right - p.shared), p) for p in candidates],
            [
                (Fraction(p.shared), p)
                for p in candidates
                if max(corpus.counts[a], corpus.counts[p.b])
                <= 2 * min(corpus.counts[a], corpus.counts[p.b])
            ],
        )
        for mode, scored in enumerate(options):
            expected = Match(0, left, 0, 0)
            if scored:
                score, expected = max(scored, key=lambda entry: (entry[0], -entry[1].b))
                ties += sum(other == score for other, _ in scored) > 1
            require(
                top[(a, mode)] == expected, (rep, a, mode, expected, top[(a, mode)])
            )
        grid = {
            cell: (min(pool, key=lambda match: mix_pair(a, match.b)), len(pool))
            for cell, pool in groups.items()
        }
        require(direct_grid.get(a, {}) == grid, (rep, "grid ranking", a))
        slots += len(grid)
    print(
        f"{rep}: {sum(map(len, support.values()))} support entries, {len(anchors)} reranked anchors, {ties} tied optima, {slots} checked grid representatives"
    )


class Audit:
    """Validate artifact values and independently reproduce proposal selection."""

    def __init__(self) -> None:
        """Read the source data and the frozen artifact tables."""
        self.corpus = Corpus()
        self.manifests = {
            stage: list(tsv(HERE / f"{stage}.tsv"))
            for stage in ("first", "pairs", "grid", "extra")
            if stage != "extra" or (HERE / "extra.tsv").exists()
        }
        self.top: dict[str, dict[tuple[int, int], Match]] = {}
        self.grid_pools: dict[tuple[str, int], list[tuple[int, Match, Use]]] = (
            defaultdict(list)
        )
        self.displayed: dict[str, str] = {}
        self.checked: Counter[str] = Counter()

    def record(
        self, label: str, split: str, a: int, p: Match, use: Use
    ) -> tuple[str, ...]:
        """Build the expected manifest columns from a selected placement."""
        words, counts = self.corpus.words, self.corpus.counts
        shown = use.display(words[p.b])
        code = digest(shown).hex()[:20]
        require(
            self.displayed.setdefault(code, shown) == shown, ("display collision", code)
        )
        return tuple(
            map(
                str,
                (
                    label,
                    split,
                    use.doc,
                    use.row,
                    use.pos,
                    words[a],
                    words[p.b],
                    counts[a],
                    counts[p.b],
                    p.left,
                    p.right,
                    p.shared,
                    self.corpus.novelty(use, p.b),
                    code,
                ),
            )
        )

    def selected(self, stage: str, records: Iterable[tuple[str, ...]]) -> None:
        """Compare the complete expected set of method-by-placement rows."""
        expected = Counter(records)
        actual = Counter(tuple(row.values()) for row in self.manifests[stage])
        require(
            expected == actual,
            (
                stage,
                "selection",
                list((expected - actual).items())[:2],
                list((actual - expected).items())[:2],
            ),
        )
        n = actual.total()
        print(
            f"{stage}: {n} placements, {len({r[-1] for r in actual})} distinct displays, {self.checked[stage]} exact support/intersection checks"
        )

    def representation(self, rep: str) -> None:
        """Validate support values in the manifests and rerank sampled anchors."""
        corpus = self.corpus
        support = corpus.supports(rep)
        top: dict[tuple[int, int], Match] = {}
        for a, b, mode, left, right, shared in ints(WORK / f"{rep}.tsv"):
            key = (a, mode)
            require(
                a > 0 and a != b and mode in range(len(MODES)) and key not in top,
                (rep, "rank identity", a, b, mode),
            )
            require(
                left == len(support[a]) and right == len(support[b]),
                (rep, "rank support", a, b, mode),
            )
            require(
                0 < shared <= min(left, right) if b else shared == 0,
                (rep, "rank intersection bounds", a, b, mode),
            )
            top[key] = Match(b, left, right, shared)
        require(len(top) == len(corpus.alpha) * len(MODES), (rep, "rank rows"))
        self.top[rep] = top

        @lru_cache(maxsize=80)
        def key_set(word: int) -> set[int]:
            return set(support[word])

        sampled: set[int] = set()
        for stage, rows in self.manifests.items():
            for row in rows:
                label = row["check"]
                selected_rep = (
                    FIRST[label][0] if stage == "first" else label.split("-", 1)[0]
                )
                if label in {"forward", "reverse"}:
                    selected_rep = "near"
                if selected_rep != rep:
                    continue
                a, b = (corpus.ids[row[k]] for k in ("a", "b"))
                sampled.add(a)
                left, right = len(support[a]), len(support[b])
                smaller, larger = (a, b) if left < right else (b, a)
                shared = len(key_set(larger).intersection(support[smaller]))
                recorded = tuple(int(row[k]) for k in ("size_a", "size_b", "shared"))
                require(
                    (left, right, shared) == recorded,
                    (rep, stage, a, b, (left, right, shared), recorded),
                )
                self.checked[stage] += 1
        key_set.cache_clear()

        anchors = set(
            sorted(sampled, key=lambda a: digest(f"independent-rank/{rep}/{a}"))[:8]
        )
        anchors.update(
            sorted(corpus.alpha, key=corpus.counts.__getitem__, reverse=True)[:3]
        )
        empty = next((a for a in corpus.alpha if not support[a]), None)
        if empty is not None:
            anchors.add(empty)
        direct_grid: dict[int, dict[int, tuple[Match, int]]] = defaultdict(dict)
        for a, b, cell, left, right, shared, n in ints(WORK / f"{rep}-grid.tsv"):
            require(
                a > 0 and b > 0 and a != b and n > 0 and 0 < shared <= min(left, right),
                (rep, "grid identity or bounds", a, b, cell),
            )
            require(
                left == len(support[a]) and right == len(support[b]),
                (rep, "grid support", a, b),
            )
            require(cell == cell_for(shared, left), (rep, "grid cell", a, b, cell))
            match = Match(b, left, right, shared)
            if a in anchors:
                require(
                    cell not in direct_grid[a], (rep, "duplicate grid slot", a, cell)
                )
                direct_grid[a][cell] = (match, n)
            if rep != "joint" and (use := corpus.first_use("test", a, b)) is not None:
                self.grid_pools[(rep, cell)].append((a, match, use))
        audit_ranks(corpus, rep, support, top, anchors, direct_grid=direct_grid)

    def first(self) -> None:
        """Reconstruct the four development censuses and unchanged controls."""
        records = []
        controls = set()
        for label, (rep, percent, minimum, two) in FIRST.items():
            for a in self.corpus.held["dev"]:
                match = self.top[rep].get((a, 0))
                if (
                    match is None
                    or match.shared < minimum
                    or 100 * match.shared < percent * match.left
                ):
                    continue
                use = self.corpus.first_use("dev", a, match.b, two=two)
                if use is not None:
                    records.append(self.record(label, "dev", a, match, use))
                    controls.add(digest(use.display(self.corpus.words[a])).hex()[:20])
        self.selected("first", records)
        expected = sorted(
            controls - self.displayed.keys(), key=lambda key: digest(f"control/{key}")
        )[:120]
        require(
            (HERE / "controls.txt").read_text().split() == expected,
            "control placements",
        )
        print(f"first: {len(expected)} unchanged controls")

    def pairs(self) -> None:
        """Reconstruct the paired methods, frequency draws and both directions."""
        corpus = self.corpus
        eligible = [
            a
            for a in corpus.held["dev"]
            if corpus.counts[a] >= 20
            and all(self.top[rep][(a, m)].b for rep in REPS for m in range(len(MODES)))
        ]
        eligible.sort(key=lambda a: digest(f"cross-2027/{corpus.words[a]}"))
        records = []
        for a in eligible[:640]:
            use = corpus.held["dev"][a][0]
            for rep in REPS:
                for m, mode in enumerate(MODES):
                    records.append(
                        self.record(
                            f"{rep}-{mode}", "dev", a, self.top[rep][(a, m)], use
                        )
                    )
            opts = sorted(
                (
                    b
                    for b in corpus.alpha
                    if a != b
                    and corpus.counts[a] <= 2 * corpus.counts[b] <= 4 * corpus.counts[a]
                ),
                key=corpus.words.__getitem__,
            )
            idx = int.from_bytes(digest(f"control-word/{corpus.words[a]}")) % len(opts)
            records.append(
                self.record("control", "dev", a, Match(opts[idx], 0, 0, 0), use)
            )
        pairs = 0
        for a in corpus.alpha:
            match = self.top["near"][(a, 0)]
            b, left, right, shared = match
            if shared < 6 or 10 * shared < 9 * left or 2 * shared > right:
                continue
            forward = corpus.first_use("dev", a, b)
            reverse = corpus.first_use("dev", b, a)
            if forward is not None and reverse is not None:
                records.extend(
                    (
                        self.record("forward", "dev", a, match, forward),
                        self.record(
                            "reverse", "dev", b, Match(a, right, left, shared), reverse
                        ),
                    )
                )
                pairs += 1
        self.selected("pairs", records)
        print(
            f"pairs: {len(eligible)} eligible sources, {pairs} two-direction pairs, {min(len(eligible), 640)} frequency-only controls"
        )

    def grid(self) -> None:
        """Reconstruct the eligible cell inventories and the ordered draws."""
        for (rep, cell), pool in self.grid_pools.items():
            require(
                len({a for a, _, _ in pool}) == len(pool),
                (rep, cell, "duplicate source"),
            )
            pool.sort(
                key=lambda entry: digest(
                    f"candidate-grid/{rep}/{cell}/{self.corpus.words[entry[0]]}"
                )
            )
        early: dict[tuple[str, int], int] = {}
        for stage in ("grid", "extra"):
            if stage not in self.manifests:
                continue
            planned = {
                (p["rep"], int(p["cell"])): p for p in tsv(HERE / f"{stage}-plan.tsv")
            }
            expected = self.grid_pools.keys()
            if stage == "extra":
                expected = {
                    (r["rep"], int(r["cell"]))
                    for r in tsv(HERE / "grid-results.tsv")
                    if r["verdict"] == "extend"
                }
            require(planned.keys() == expected, (stage, "planned cells"))
            records = []
            for (rep, cell), p in planned.items():
                pool = self.grid_pools[(rep, cell)]
                n = int(p["n"])
                require(
                    len(pool) == int(p["inventory"]) and 0 < n <= len(pool),
                    (stage, rep, cell, "inventory"),
                )
                require(
                    (int(p["count_bin"]), int(p["percent_bin"]))
                    == (cell // 11, min(10 * (cell % 11), 95)),
                    (stage, rep, cell, "band labels"),
                )
                start = 0 if stage == "grid" else early[(rep, cell)]
                require(start < n, (stage, rep, cell, "overlapping draw"))
                for a, match, use in pool[start:n]:
                    records.append(
                        self.record(f"{rep}-{cell:02}", "test", a, match, use)
                    )
                if stage == "grid":
                    early[(rep, cell)] = n
            self.selected(stage, records)
            print(f"{stage}: {len(planned)} occupied cells")


def main() -> None:
    """Recompute membership, selections and sampled rankings."""
    audit = Audit()
    for rep in REPS:
        audit.representation(rep)
    audit.first()
    audit.pairs()
    audit.grid()


if __name__ == "__main__":
    main()
