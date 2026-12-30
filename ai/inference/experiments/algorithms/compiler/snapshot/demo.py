"""Compare the Space AI word demo against a read-only snapshot of its decisions."""

# ruff: file-ignore[private-member-access]  # Benchmark the existing internal routines.

from __future__ import annotations

import csv
import importlib
import itertools
import mmap
import operator
import random
import re
import resource
import struct
import subprocess
import sys
from bisect import bisect_left
from pathlib import Path
from time import perf_counter_ns
from typing import TYPE_CHECKING, Protocol, cast

if TYPE_CHECKING:
    from enum import Enum

# Load the demo from a sibling checkout on PYTHONPATH with its own Python.
demo = importlib.import_module("space.demo")
graph = importlib.import_module("space.core.graph.comparison_graph")
choices = {
    1: demo.Similarity.FIRST,
    2: demo.Similarity.EQUAL,
    4: demo.Similarity.SECOND,
}


class Question(Protocol):
    """Parts of the external Space AI API used in the adapter."""

    def is_about_entities(self) -> bool:
        """Check whether every participant is an Entity."""
        ...

    def expand_squared_distance_difference(self) -> dict[frozenset[object], int]:
        """Return signed coefficients of squared distances."""
        ...


class Row:
    """Give Space AI's matching code a membership test over mapped integers."""

    def __init__(self, snapshot: Snapshot, pair: frozenset[object]) -> None:
        """Keep the source pair for this row."""
        self.snapshot = snapshot
        self.pair = pair

    def __contains__(self, other: frozenset[object]) -> bool:
        """Include the source even if unobserved."""
        return self.pair == other or self.snapshot.reaches(
            self.snapshot.group(self.pair), self.snapshot.group(other)
        )


class Snapshot:
    """Adapter for the 26 demo questions and trusted individual-only input."""

    _infer_from_paths_and_agreement = (
        graph.ComparisonGraph._infer_from_paths_and_agreement
    )
    _infer_midpoint_preference = graph.ComparisonGraph._infer_midpoint_preference

    def __init__(self, path: Path, *, bits: bool = False) -> None:
        """Map the snapshot and optionally load its source bit vector."""
        self.bits = path.with_suffix(".bits").read_bytes() if bits else None
        with path.open("rb") as f:
            data = memoryview(mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ))
        offsets = struct.unpack_from("<16Q", data, 8)
        if (
            sys.byteorder != "little"
            or data[:8] != b"SPACE001"
            or offsets[-1] != len(data)
            or list(offsets) != sorted(offsets)
        ):
            raise ValueError("Unsupported snapshot")
        self.sections = [
            data[lo:hi].cast("B" if i == 1 else "I")
            for i, (lo, hi) in enumerate(itertools.pairwise(offsets))
        ]
        self.entities: dict[int, object] = {}
        self.ids: dict[object, int] = {}
        self.sizes: list[int] = []

    def label(self, number: int) -> memoryview:
        """Read the canonical UTF-8 bytes of one sense label."""
        offsets, data = self.sections[:2]
        return data[offsets[number] : offsets[number + 1]]

    def entity(self, number: int) -> object:
        """Share Entity identity between label lookup and exact inference."""
        if number not in self.entities:
            name = bytes(self.label(number)).decode()
            entity = graph.Entity(re.sub(r"\[\d+\]$", "", name))
            self.ids[entity] = number
            self.entities[number] = entity
        return self.entities[number]

    def __getitem__(self, name: str) -> object:
        """Supply the demo's label-to-Entity lookup."""
        slots = self.sections[2]
        key = name.removesuffix("[1]").encode()
        index = 2166136261
        for byte in key:
            index = ((index ^ byte) * 16777619) & 0xFFFFFFFF
        index %= len(slots)
        while slots[index]:
            number = slots[index] - 1
            if self.label(number) == key:
                return self.entity(number)
            index = (index + 1) % len(slots)
        raise KeyError(name)

    def group(self, pair: frozenset[object]) -> int | None:
        """Find a contracted group for a pair, if observed."""
        if len(pair) != 2 or any(e not in self.ids for e in pair):
            return None
        a, b = sorted(self.ids[member] for member in pair)
        offsets, larger, groups = self.sections[7:10]
        end = offsets[a + 1]
        i = bisect_left(larger, b, offsets[a], end)
        return groups[i] if i < end and larger[i] == b else None

    def reaches(self, start: int | None, end: int | None) -> bool:
        """Use a complete row or fall back to graph search."""
        if start is None or end is None:
            return False
        if start == end:
            return True
        limit, rows, ids = self.sections[12:]
        if start > end or limit[start] < end:
            return False
        if rows:
            lo, hi = rows[start], rows[start + 1]
            if lo == hi:
                return False
            if ids[lo]:
                index = bisect_left(ids, end, lo, hi)
                return index < hi and ids[index] == end
        return self._search(start, end)

    def _search(self, start: int, end: int) -> bool:
        edges, destinations, limit = self.sections[10:13]
        pending = [start]
        seen = {start}
        while pending:
            v = pending.pop()
            for other in destinations[edges[v] : edges[v + 1]]:
                if other == end:
                    return True
                if other > end:
                    break
                if limit[other] >= end and other not in seen:
                    pending.append(other)
                    seen.add(other)
        return False

    def _find_reachable_pairs(
        self, start: frozenset[object], _stop: frozenset[object]
    ) -> Row:
        return Row(self, start)

    def _cache_answer(self, _comparisons: object, _answer: object) -> None:
        # No inferred edges are added to a read-only snapshot.
        pass

    def has_no_predecessor(self, pair: frozenset[object]) -> bool:
        """Test whether a distance has no shorter or tied predecessor."""
        group = self.group(pair)
        if group is None:
            return True
        if self.bits is not None:
            return bool(self.bits[group // 8] & (1 << (group % 8)))
        return (
            group not in self.sections[11]
            and operator.countOf(self.sections[9], group) == 1
        )

    def source_bits(self) -> bytes:
        """Set one little-endian bit per singleton group with zero indegree."""
        n = len(self.sections[12])
        counts = [0] * n
        for group in self.sections[9]:
            counts[group] += 1
        for destination in self.sections[11]:
            counts[destination] = 0
        bits = bytearray((n + 7) // 8)
        for i, count in enumerate(counts):
            if count == 1:
                bits[i // 8] |= 1 << (i % 8)
        return bytes(bits)

    def _decisions(self, terms: dict[frozenset[object], int]) -> list[object]:
        facts, partition, rows, ids = self.sections[3:7]
        components = {partition[self.ids[e]] for pair in terms for e in pair}
        numbers = sorted(i for c in components for i in ids[rows[c] : rows[c + 1]])
        self.sizes.append(len(numbers))
        if len(numbers) > 100:
            raise ValueError("Unexpected large solver request in word demo")
        result = []
        for i in numbers:
            p, a, b, answer = facts[4 * i : 4 * i + 4]
            question = demo.Question(self.entity(p), self.entity(a), self.entity(b))
            result.append(question.with_answer(choices[answer]))
        return result

    def forced(self, question: Question) -> Enum | None:
        """Use the demo's paths, Agreement, matching, midpoint and exact routines."""
        answer = self._infer_from_paths_and_agreement(question)
        if answer is not None or question.is_about_entities():
            return cast("Enum | None", answer)
        terms = question.expand_squared_distance_difference()
        order = {pair: Row(self, pair) for pair in terms}
        answer = graph.matching.infer_answer(terms, order)
        if answer is None:
            answer = self._infer_midpoint_preference(question)
        if answer is not None:
            return cast("Enum | None", answer)
        # Space AI's _proves_open with the same incoming-edge test after tie merging.
        total = sum(terms.values())
        if total == 0 or any(
            total * (total - n) < 0 and self.has_no_predecessor(pair)
            for pair, n in terms.items()
        ):
            return None
        return cast(
            "Enum | None",
            graph.exact.infer_answer(self._decisions(terms), question, terms),
        )


def measure(root: Path, method: str, batch: str) -> None:
    """Run a fresh child, emitting comparable answers and internal timings."""
    start = perf_counter_ns()
    if method == "csv":
        model, labels = demo.words.load()
    else:
        mode = method.removesuffix("-bits")
        model = labels = Snapshot(root / f"words-{mode}.space", bits=mode != method)
    loaded = perf_counter_ns()
    questions = (
        [demo.Question(labels["cat"], labels["dog"], labels["man"])]
        if batch == "one"
        else demo._make_word_questions(labels)
    )
    answers = [model.forced(question) for question in questions]
    done = perf_counter_ns()
    if isinstance(model, Snapshot) and batch == "demo" and model.sizes != [2] * 6:
        raise AssertionError(model.sizes)
    masks = {choice: str(mask) for mask, choice in choices.items()}
    output = "".join(masks[x] if x else "7" for x in answers)
    print(output, loaded - start, done - loaded)


def run(root: Path, out: Path) -> None:
    """Time randomized paired trials with a shared, warm OS cache."""
    rng = random.Random(18413)  # ruff: ignore[suspicious-non-cryptographic-random-usage]  # Fixed order.
    for mode in ("search", "lists"):
        path = root / f"words-{mode}.space"
        path.with_suffix(".bits").write_bytes(Snapshot(path).source_bits())
    with out.open("x", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(
            [
                "block",
                "batch",
                "method",
                "order",
                "wall_ns",
                "cpu_ns",
                "load_ns",
                "query_ns",
                "answers",
            ]
        )
        for block in range(-1, 16):
            for batch in rng.sample(["one", "demo"], 2):
                expected = None
                for index, method in enumerate(
                    rng.sample(
                        ["csv", "search", "lists", "search-bits", "lists-bits"], 5
                    )
                ):
                    cmd = [sys.executable, "-B", __file__, str(root), method, batch]
                    before = resource.getrusage(resource.RUSAGE_CHILDREN)
                    start = perf_counter_ns()
                    result = subprocess.check_output(cmd, text=True, timeout=10)
                    elapsed = perf_counter_ns() - start
                    after = resource.getrusage(resource.RUSAGE_CHILDREN)
                    cpu = (
                        after.ru_utime
                        + after.ru_stime
                        - before.ru_utime
                        - before.ru_stime
                    )
                    answers, load, query = result.split()
                    if expected is None:
                        expected = answers
                    elif expected != answers:
                        raise AssertionError((block, batch, method, expected, answers))
                    if block >= 0:
                        writer.writerow(
                            [
                                block,
                                batch,
                                method,
                                index,
                                elapsed,
                                round(cpu * 1e9),
                                load,
                                query,
                                answers,
                            ]
                        )
                file.flush()


def check(root: Path) -> None:
    """Verify the sidecar and all stored answers independently of timing."""
    for mode in ("search", "lists"):
        model = Snapshot(root / f"words-{mode}.space", bits=True)
        observed = set()
        incoming = set()
        for p, a, b, answer in demo.words.read_rows():
            question = demo.Question(model[p], model[a], model[b])
            if model.forced(question) is not answer:
                raise AssertionError((mode, p, a, b))
            first, second = next(question.iter_comparisons())
            observed.update((first, second))
            if answer is not demo.Similarity.SECOND:
                incoming.add(second)
            if answer is not demo.Similarity.FIRST:
                incoming.add(first)
        if len(observed) != len(model.sections[9]) or any(
            model.has_no_predecessor(pair) != (pair not in incoming)
            for pair in observed
        ):
            raise AssertionError("Incoming-edge check failed")
        print(mode, len(observed), "observed pairs checked")


def summarize(path: Path) -> None:
    """Print medians in milliseconds and intervals for the 16 reported contrasts."""
    from statistics import median  # ruff: ignore[import-outside-top-level]  # Keep timed launches unchanged.

    with path.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    tests = [
        ("csv", "search-bits"),
        ("search-bits", "lists-bits"),
        ("search", "search-bits"),
        ("lists", "lists-bits"),
    ]
    if len(rows) != 160:
        raise ValueError("Expected 16 blocks with two batches of five methods")
    for batch in ("one", "demo"):
        values: dict[tuple[str, str], list[float]] = {}
        for method in ("csv", "search", "search-bits", "lists", "lists-bits"):
            records = [r for r in rows if r["batch"] == batch and r["method"] == method]
            if [int(r["block"]) for r in records] != list(range(16)):
                raise ValueError("Unexpected block order")
            cols = ("wall_ns", "cpu_ns", "load_ns", "query_ns")
            for key in cols:
                values[(method, key)] = [int(r[key]) / 1e6 for r in records]
            print(batch, method, *(median(values[(method, k)]) for k in cols))
        for left, right in tests:
            for key in ("wall_ns", "query_ns"):
                ratios = sorted(
                    a / b
                    for a, b in zip(
                        values[(left, key)], values[(right, key)], strict=True
                    )
                )
                # 2 * P(Binomial(16, 0.5) <= 1) <= 0.05 / 16.
                print(left, right, key, median(ratios), (ratios[1], ratios[-2]))


if __name__ == "__main__":
    if sys.argv[1] == "--check":
        check(Path(sys.argv[2]))
    elif sys.argv[1] == "--summarize":
        summarize(Path(sys.argv[2]))
    elif len(sys.argv) == 4:
        measure(Path(sys.argv[1]), sys.argv[2], sys.argv[3])
    else:
        run(Path(sys.argv[1]), Path(sys.argv[2]))
