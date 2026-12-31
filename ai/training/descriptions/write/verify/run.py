"""Audit a description experiment without using the writer or its lookup tables."""

from __future__ import annotations

import argparse
import subprocess
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from itertools import zip_longest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.descriptions.write.verify.load import (
    DATA,
    ROOT,
    Pairs,
    check_raw,
    numbers,
    requests,
    sample,
    traces,
)
from ai.training.descriptions.write.verify.positions import (
    Boundaries,
    Proposal,
    Source,
    score,
)
from ai.training.descriptions.write.verify.votes import Answer, Decisions, Present

if TYPE_CHECKING:
    from ai.training.descriptions.write.verify.load import Key, Request, Samples
    from ai.training.descriptions.write.verify.positions import Words

HERE = Path(__file__).parent


def compile_binary(work: Path, kind: str) -> Path:
    """Build only the verifier. Do not use a writer library."""
    out = work / kind
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-Wall",
            "-Wextra",
            "-Werror",
            HERE / f"{kind}.cpp",
            "-o",
            out,
        ],
        check=True,
    )
    return out


def scan(path: Path, kind: str, data: Path, lines: list[str]) -> Path:
    """Send visible Collections to the independent scans."""
    destination = path / (kind + ".txt")
    with destination.open("w", encoding="ascii") as f:
        subprocess.run(
            [compile_binary(path, kind), data],
            input="".join(line + "\n" for line in lines),
            text=True,
            stdout=f,
            check=True,
        )
    return destination


@dataclass
class Witnesses:
    """An independent list of confirmations for one sampled paragraph."""

    visible: Words
    best: dict[int, Source] = field(default_factory=dict)
    inside: list[Present] = field(default_factory=list)
    direct: dict[int, tuple[Answer, Answer]] = field(default_factory=dict)
    count: int = 0
    sampled: int = 0

    def accept(
        self, pairs: Pairs, where: int, width: int, positions: list[int]
    ) -> None:
        """Restore article positions by binary search of starts."""
        starts = pairs.prose.starts
        for p in positions:
            page = bisect_right(starts, p) - 1
            previous = p - starts[page]
            extra = score(self.visible, pairs.prose.row(page), where, previous, width)
            candidate = Source(page, where, previous, width, extra)
            current = self.best.get(page)
            if not current or candidate.rank() < current.rank():
                self.best[page] = candidate
        self.count += len(positions)

    def derive(
        self, pairs: Pairs, expected: list[Words], report: Counter[str]
    ) -> Decisions:
        """Check every page retained, including those outside the top vote."""
        report["sampled_intervals"] += self.sampled
        report["checked_positions"] += self.count
        choices = sorted(self.best.values(), key=Source.rank)[:256]
        edges = Boundaries(self.visible)
        group = [
            Proposal(s, edges, pairs.prose.row(s.page), pairs.names.row(s.page))
            for s in choices
        ]
        actual = [p.trace() for p in group]
        if actual != expected:
            first = next((x, y) for x, y in zip_longest(actual, expected) if x != y)
            raise ValueError("Different supporters", first)
        report["retained"] += len(group)
        report["moved"] += sum(bool(p.steps) for p in group)
        report["multiple"] += sum(len(p.steps) > 1 for p in group)
        report["rejected_reverse"] += sum(not p.reversible for p in group)
        report["steps"] += sum(len(p.steps) for p in group)
        report["unequal"] += sum(m.w != m.v for p in group for m in p.steps)
        report["fallback_blank"] += int(not group)
        return Decisions(
            self.visible, group, pairs.observed, pairs.frequency, self.inside
        )


def numbered(records: Samples, ids: dict[str, int]) -> dict[Key, Words]:
    """Keep only the visible positions of each prompt."""
    return {k: tuple(map(ids.__getitem__, q.tokens)) for k, q in records.items()}


def read_sites(
    rows: Path, seen: dict[int, Witnesses], pages: list[int], pairs: Pairs
) -> None:
    """Retain the best alignment per training page."""
    with rows.open(encoding="ascii") as f:
        for record in f:
            number, where, width, count, *positions = map(int, record.split())
            found = seen[pages[number]]
            found.sampled += count > len(positions)
            found.accept(pairs, where, width, positions)


def read_direct(details: Path, seen: dict[int, Witnesses], pairs: Pairs) -> None:
    """Check whole descriptions in the visible words and the literal controls."""

    def reply(p: int) -> Answer:
        return Answer("end", pairs.names.tail(p)) if p else Answer("pass", ())

    with details.open(encoding="ascii") as f:
        for line in f:
            page, kind, *rest = line.split()
            found = seen[int(page)]
            if kind == "present":
                i, n, times, article = map(int, rest)
                found.inside.append(Present(found.visible[i : i + n], times, article))
            else:
                a, b = map(int, rest)

                found.direct[int(kind)] = (reply(a), reply(b))


def inspect(
    base: Path, work: Path, pairs: Pairs, inputs: dict[Key, Words]
) -> dict[int, Witnesses]:
    """Prepare both direct enumeration inputs and collect the supporting positions."""
    index = base / "index"
    pages = sorted(i for i, k in inputs if not k)
    seen = {i: Witnesses(inputs[(i, 0)]) for i in pages}
    prompts = [" ".join(map(str, seen[i].visible)) for i in pages]
    rows = scan(work, "search", index / "source" / "text", prompts)
    read_sites(rows, seen, pages, pairs)
    lines = [" ".join(map(str, (*q, *words))) for q, words in inputs.items()]
    details = scan(work, "descriptions", index, lines)
    read_direct(details, seen, pairs)
    return seen


def check_reply(
    record: Request,
    actual: dict[str, Answer],
    ids: dict[str, int],
    report: Counter[str],
) -> None:
    """Compare token sequences and terminal states at one opening."""
    if actual.keys() != record.replies.keys():
        raise ValueError("Wrong list of writers", actual.keys() ^ record.replies.keys())
    for key, reply in actual.items():
        state, spelling = record.replies[key]
        expected = Answer(state, tuple(map(ids.__getitem__, spelling)))
        if reply != expected:
            raise ValueError((record.page, record.cut, key, reply, expected))
    report["prefix_answers" if record.cut else "blank_answers"] += len(actual)
    report["prefixes" if record.cut else "paragraphs"] += 1
    report["changed_prefix" if record.cut else "changed_blank"] += (
        actual["repeated"] != actual["shared"]
    )
    report["literal_pass"] += actual["literal"].state == "pass"
    report["literal_end"] += actual["literal"] == Answer("end", ())


def run(
    base: Path,
    queries: Path,
    split: str,
    pages: set[int],
    work: Path,
) -> Counter[str]:
    """Use the independently derived positions to reconstruct every issued reply."""
    records = requests(queries, base, split, pages)
    index = base / "index"
    pairs = Pairs(index)
    report: Counter[str] = Counter()
    ids = numbers(index, records.values())
    inputs = numbered(records, ids)
    print(f"{len(pages)} paragraphs, {len(records)} requests", flush=True)
    seen = inspect(base, work, pairs, inputs)
    reference = traces(base, split, pages)
    keys: dict[int, list[int]] = defaultdict(list)
    for i, k in records:
        keys[i].append(k)
    for i, witnesses in seen.items():
        try:
            decisions = witnesses.derive(pairs, reference[i], report)
            for k in keys[i]:
                candidate = decisions.answer(
                    inputs[(i, k)] if k else (), *witnesses.direct[k]
                )
                check_reply(records[(i, k)], candidate, ids, report)
        except ValueError as error:
            error.add_note(f"article ordinal {i}")
            raise
    return report


def main() -> None:
    """Revisit a sealed development or test run."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("The pilot uses development rows only")
    base = ROOT / "pilot" if args.pilot else ROOT
    queries = DATA / "checks" / ("pilot" if args.pilot else "")
    pages = sample(base, args.split, pilot=args.pilot)
    folder = ROOT / "verify"
    folder.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=folder) as t:
        counts = run(base, queries, args.split, pages, Path(t))
    if args.pilot:
        counts["raw_pairs"] = check_raw(base / "index", Pairs(base / "index"))
    for label, total in sorted(counts.items()):
        print(label, total)
    print("All recorded fields and replies agree.")


if __name__ == "__main__":
    main()
