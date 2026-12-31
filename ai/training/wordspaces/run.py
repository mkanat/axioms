"""Recover spaces and then continue a prefix using the inferred units."""

from __future__ import annotations

import argparse
import hashlib
import subprocess
from collections import Counter
from dataclasses import dataclass
from itertools import accumulate, islice, pairwise
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

type Row = tuple[bytes, ...]
ROOT = Path("tmp/symbols")
WORK = ROOT / "wordspaces/work"
SOURCE = Path(__file__).with_name("align.cpp")
RULES = (
    "contact",
    "insertions",
    "left",
    "right",
    "pooled",
    "both",
    "repeat1",
    "repeat2",
    "repeat3",
    "repeat4",
    "revised",
    "shuffled-start",
    "shuffled",
    "joined-start",
    "joined",
)
DELETE = bytes(i for i in range(256) if not 97 <= i <= 122)
DELETE_EXCEPT_SPACES = DELETE.replace(b" ", b"")


def build(executable: Path) -> None:
    """Build the position tables and query code with a C++20 compiler."""
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-Wall",
            "-Wextra",
            "-O3",
            str(SOURCE),
            "-o",
            str(executable),
        ],
        check=True,
    )


def letters(raw: bytes) -> bytes:
    """Erase spaces, punctuation, digits, non-ASCII characters and case."""
    return raw.lower().translate(None, DELETE)


def projected(path: Path) -> Iterator[Row]:
    """Keep token boundaries for scoring. A token may disappear completely."""
    with path.open("rb") as rows:
        for line in rows:
            yield tuple(line.lower().translate(None, DELETE_EXCEPT_SPACES).split())


def questions(rows: list[Row]) -> list[tuple[Row, bytes]]:
    """Select one next word per eligible row after at least two predecessors."""
    result: list[tuple[Row, bytes]] = []
    for i, row in enumerate(rows):
        if len(row) < 3:
            continue
        key = hashlib.sha256(f"wordspaces:{i}".encode()).digest()
        j = 2 + int.from_bytes(key) % (len(row) - 2)
        result.append((row[:j], row[j]))
    return result


def prepare(train: Path, rows: list[Row], directory: Path) -> None:
    """Write full queries and separate truncated continuation prompts."""
    with train.open("rb") as source, (directory / "train.letters").open("wb") as out:
        for raw in source:
            out.write(letters(raw) + b"\n")
    with (directory / "queries.letters").open("wb") as out:
        for row in rows:
            out.write(b"".join(row) + b"\n")
        for prefix, _ in questions(rows):
            out.write(b"".join(prefix) + b"\n")


def unseen(
    training: Path, rows: list[Row], directory: Path, executable: Path
) -> tuple[set[bytes], set[bytes]]:
    """Audit token novelty separately from absence in the actual letter stream."""
    missing = {w for row in rows for w in row}
    for line in projected(training):
        missing.difference_update(line)
    (directory / "spellings").write_bytes(b"\n".join(sorted(missing)))
    subprocess.run([str(executable), str(directory), "seen"], check=True)
    found = set((directory / "found").read_bytes().split())
    return missing, missing - found


@dataclass
class Counts:
    """Pool correct, proposed and original positions across complete rows."""

    correct: int = 0
    proposed: int = 0
    original: int = 0

    def add(self, correct: int, proposed: int, original: int) -> None:
        """Incorporate one row."""
        self.correct += correct
        self.proposed += proposed
        self.original += original

    def f1(self) -> float:
        """Return percentage F1, scoring an empty intersection as zero."""
        return 200 * self.correct / max(1, self.original + self.proposed)

    def show(self) -> str:
        """Include exact counts, precision, recall and F1."""
        precision = 100 * self.correct / max(1, self.proposed)
        recall = 100 * self.correct / max(1, self.original)
        return (
            f"{self.correct}/{self.proposed}/{self.original} "
            f"{precision:.2f} {recall:.2f} {self.f1():.2f}"
        )


def evaluate(
    gold: list[Row],
    inferred: list[Row],
    documents: list[bytes],
    novel: tuple[set[bytes], set[bytes]],
) -> tuple[str, dict[bytes, Counts]]:
    """Compare internal gaps and the exact intervals of whole words."""
    gaps, words = Counts(), Counts()
    by_doc: dict[bytes, Counts] = {}
    seen: Counter[bytes] = Counter()
    recovered: Counter[bytes] = Counter()
    for row, guess, doc in zip(gold, inferred, documents, strict=True):
        if b"".join(row) != b"".join(guess):
            raise ValueError("Inference changed the letters")
        edges = list(accumulate(map(len, row), initial=0))
        predicted = list(accumulate(map(len, guess), initial=0))
        gaps.add(
            len(set(edges[1:-1]).intersection(predicted[1:-1])),
            max(0, len(guess) - 1),
            max(0, len(row) - 1),
        )
        spans = set(pairwise(predicted))
        hits = 0
        for word, span in zip(row, pairwise(edges), strict=True):
            exact = span in spans
            hits += exact
            if word in novel[0]:
                seen[word] += 1
                recovered[word] += exact
        words.add(hits, len(guess), len(row))
        by_doc.setdefault(doc, Counts()).add(hits, len(guess), len(row))
    scores = [gaps.show(), words.show()]
    for subset in novel:
        total = sum(seen[w] for w in subset)
        hits = sum(recovered[w] for w in subset)
        scores.append(f"{hits}/{total} {100 * hits / max(1, total):.2f}")
    return " | ".join(scores), by_doc


def contacts(
    training: Iterable[Row], prefixes: list[Row]
) -> tuple[Counter[bytes], dict[Row, Counter[bytes]]]:
    """Count followers of the needed origins only, never across rows."""
    wanted: set[Row] = set()
    for row in prefixes:
        wanted.update(origins(row))
    counts = {origin: Counter[bytes]() for origin in wanted}
    inventory: Counter[bytes] = Counter()
    for row in training:
        inventory.update(row)
        last = b""
        for i, word in enumerate(row):
            if i:
                previous = (row[i - 1],)
                if previous in counts:
                    counts[previous][word] += 1
                reverse = (b"-", word)
                if reverse in counts:
                    counts[reverse][row[i - 1]] += 1
                fixed = (b"4", last)
                if fixed in counts:
                    counts[fixed][word] += 1
            if i >= 2:
                pair = row[i - 2 : i]
                if pair in counts:
                    counts[pair][word] += 1
            last = (last + word)[-4:]
    return inventory, counts


def origins(prefix: Row) -> tuple[Row, Row, Row, Row]:
    """Use the last inferred Mass, reverse direction, four letters and two Masses."""
    return (
        prefix[-1:],
        (b"-", prefix[-1]),
        (b"4", b"".join(prefix)[-4:]),
        prefix[-2:] if len(prefix) >= 2 else (),
    )


def winners(counts: Counter[bytes]) -> set[bytes]:
    """Retain every Mass tied for the largest count at the requested position."""
    top = max(counts.values(), default=0)
    return {word for word, n in counts.items() if n == top}


def continue_rows(
    training: Iterable[Row], prefixes: list[Row], answers: list[bytes]
) -> list[float]:
    """Credit the actual next word, sharing a point uniformly at ties."""
    inventory, counts = contacts(training, prefixes)
    common = winners(inventory)
    best = {k: winners(v) for k, v in counts.items()}
    totals = [0.0] * 5
    for row, answer in zip(prefixes, answers, strict=True):
        single, reverse, fixed, pair = origins(row)
        one = best[single] or common
        choices = (
            common,
            best[reverse] or common,
            best[fixed] or common,
            one,
            best[pair] or one,
        )
        for i, options in enumerate(choices):
            if answer in options:
                totals[i] += 1 / len(options)
    return totals


def report(corpus: str, split: str, directory: Path, executable: Path) -> None:
    """Score the predictions after all alignments have finished."""
    source = ROOT / corpus
    training = source / "train.txt"
    rows = list(projected(source / f"{split}.txt"))
    docs = (source / f"{split}.ids").read_bytes().splitlines()
    prompts = questions(rows)
    print(f"{corpus} {split}, {len(rows)} rows in {len(set(docs))} documents")
    novel = unseen(training, rows, directory, executable)
    print("Distinct unseen spellings", *(len(s) for s in novel))
    print(
        "Hits/proposed/original P R F1 for gaps and words, then novel token and run recall"
    )
    results: dict[str, dict[bytes, Counts]] = {}
    prefixes: list[Row] = []
    rules = (*RULES, "sample-start", "sample") if corpus == "wiki" else RULES
    for rule in rules:
        with (directory / rule).open("rb") as answers:
            parsed = [tuple(line.split()) for line in answers]
        score, results[rule] = evaluate(rows, parsed[: len(rows)], docs, novel)
        print(f"{rule:15} {score}")
        if rule == "revised":
            prefixes = parsed[len(rows) :]
    improved = sum(
        score.f1() > results["both"][doc].f1()
        for doc, score in results["revised"].items()
    )
    print("Documents with improved whole-word F1", improved)
    continuation(training, directory, prompts, prefixes)


def continuation(
    training: Path,
    directory: Path,
    prompts: list[tuple[Row, bytes]],
    prefixes: list[Row],
) -> None:
    """Use the inferred units and then the supplied boundaries as a reference."""
    for (prefix, _), inferred in zip(prompts, prefixes, strict=True):
        if b"".join(prefix) != b"".join(inferred):
            raise ValueError("A prompt changed")
    targets = [w for _, w in prompts]
    with (directory / "units").open("rb") as units:
        sample = [tuple(line.split()) for line in units]
    earned = continue_rows(sample, prefixes, targets)
    reference = continue_rows(
        islice(projected(training), len(sample)), [p for p, _ in prompts], targets
    )
    print(f"Next Mass on {len(prompts)} prefixes, using {len(sample)} training rows")
    print("Common, preceding, four letters, one, two, two with original spaces")
    for credit in [*earned, reference[-1]]:
        print(f"{credit:.3f} ({100 * credit / len(prompts):.2f}%)")


def main() -> None:
    """Run the complete experiment, independently for each named corpus."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--corpus", choices=("wiki", "books"))
    args = parser.parse_args()
    WORK.mkdir(parents=True, exist_ok=True)
    executable = WORK / "align"
    build(executable)
    for name, minimum, width in (("books", 10, 11), ("wiki", 100, 12)):
        if args.corpus and args.corpus != name:
            continue
        source = ROOT / name
        directory = WORK / name / args.split
        directory.mkdir(parents=True, exist_ok=True)
        rows = list(projected(source / f"{args.split}.txt"))
        prepare(source / "train.txt", rows, directory)
        modes = ["normal", "shuffled", "joined"]
        if name == "wiki":
            modes.append("sample")
        for mode in modes:
            subprocess.run(
                [str(executable), str(directory), str(minimum), str(width), mode],
                check=True,
            )
        report(name, args.split, directory, executable)


if __name__ == "__main__":
    main()
