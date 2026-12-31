"""Audit the table, selected questions, hidden prefixes and principal outcomes."""

from __future__ import annotations

import csv
import struct
from array import array
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from typing import TYPE_CHECKING

from ai.training.lexicon.observations.senses.assign import selected
from ai.training.lexicon.observations.senses.cases import digest
from ai.training.lexicon.observations.senses.complete import decisions, offers
from ai.training.lexicon.observations.senses.decide import Prefix, matches
from ai.training.lexicon.observations.senses.oracle import Probe, answer
from ai.training.lexicon.observations.senses.questions import ask, material, questions
from ai.training.lexicon.observations.senses.screen import INDEX, WORK
from ai.training.lexicon.observations.senses.training import TRAIN, numbers
from ai.training.lexicon.opposites.screen import excluded_books

if TYPE_CHECKING:
    from collections.abc import Sequence
    from typing import BinaryIO

    from ai.training.lexicon.observations.senses.cases import Example
    from ai.training.lexicon.observations.senses.complete import Choice
    from ai.training.lexicon.observations.senses.decide import Result
    from ai.training.lexicon.observations.senses.oracle import Row
    from ai.training.lexicon.observations.senses.questions import Ask


def observations(file: BinaryIO, start: int, n: int) -> list[Row]:
    """Read a contiguous interval of aligned observations."""
    file.seek(48 * start)
    return list(struct.iter_unpack("=12I", file.read(n * 48)))


def book_limits() -> tuple[list[int], list[bool]]:
    """Reconstruct the train book boundaries separately."""
    limits: list[int] = []
    retained: list[bool] = []
    skip = excluded_books()
    p = 2
    with (INDEX.parent / "books.tsv").open(encoding="utf-8") as f:
        for line in f:
            split, doc, rows, count, _ = line.split()
            if split == "train":
                p += int(rows) + int(count)
                limits.append(p)
                retained.append(doc not in skip)
    if p * 4 != (INDEX / "text").stat().st_size:
        raise ValueError("Inconsistent book limits")
    return limits, retained


def context(file: BinaryIO, pos: int, word: int) -> Row:
    """Reconstruct the twelve columns directly around a point in the token stream."""
    file.seek(max(0, pos - 6) * 4)
    values = [0] * max(0, 6 - pos)
    values.extend(memoryview(file.read((13 - len(values)) * 4)).cast("I"))
    values = [*values, *([0] * (13 - len(values)))]
    if values[6] != word:
        raise ValueError("Unexpected origin")
    for j in range(6):
        if 0 in values[j:6]:
            values[j] = 0
        if 0 in values[7 : 8 + j]:
            values[7 + j] = 0
    return (*values[:6], *values[7:])


def table(starts: Sequence[int], alpha: bytes) -> None:
    """Compare the old position index with samples in each exposure band."""
    limits, retained = book_limits()
    old = numbers(INDEX / "counts")
    uses = numbers(TRAIN / "exposure.bin")
    selected: defaultdict[int, list[int]] = defaultdict(list)
    for w, n in enumerate(uses):
        if alpha[w] and 0 < n <= 700000 and len(selected[n.bit_length()]) < 4:
            selected[n.bit_length()].append(w)
    row_count = 0
    total = 0
    with (
        (INDEX / "positions").open("rb") as original,
        (INDEX / "text").open("rb") as words,
        (TRAIN / "positions.bin").open("rb") as columns,
    ):
        for group in selected.values():
            for w in group:
                raw: array[int] = array("I")
                original.seek(4 * old[w])
                raw.fromfile(original, old[w + 1] - old[w])
                places = sorted(p for p in raw if retained[bisect_right(limits, p)])
                n = len(places)
                k = min(n, 65536)
                if n != uses[w] or starts[w + 1] - starts[w] != k:
                    raise ValueError("Wrong exposure")
                for j in sorted({(k - 1) * i // 32 for i in range(33)}):
                    chosen = int(Fraction(2 * j + 1, 2 * k) * n)
                    expected = context(words, places[chosen], w)
                    if observations(columns, starts[w] + j, 1) != [expected]:
                        raise ValueError("Disagreement in position table")
                    row_count += 1
                total += 1
    print(total, "origins", row_count, "original positions verified")


def recount(starts: Sequence[int], alpha: bytes) -> None:
    """Recount selected joint and separate agreements and every offered tie."""
    scores = matches()
    proposals = offers()
    with (WORK / "questions.tsv").open(encoding="ascii") as f:
        raw = [Probe.read(r) for r in f]
    groups: defaultdict[tuple[int, int], int] = defaultdict(int)
    count = 0
    with (TRAIN / "positions.bin").open("rb") as file:
        for q in sorted(raw, key=lambda p: digest("recount", p.key)):
            if q.center >= len(alpha):
                continue
            n = starts[q.center + 1] - starts[q.center]
            key = q.prefix, n.bit_length()
            if groups[key] >= 3:
                continue
            groups[key] += 1
            rows = observations(file, starts[q.center], n)
            if scores[q.key] != answer(q, rows):
                raise ValueError("Incorrect supporting evidence")
            if q.prefix:
                for last in (0, q.context[5]):
                    seen = Counter(
                        r[6] for r in rows if alpha[r[6]] and (not last or r[5] == last)
                    )
                    offer = proposals[Prefix(q.center, last)]
                    bound = min((n for _, n in seen.most_common(5)), default=1)
                    top = {k: v for k, v in seen.items() if v >= bound}
                    if offer != (seen.total(), len(seen), top):
                        raise ValueError("Missing or extra offered words")
            count += n
    print(sum(groups.values()), "requests", count, "sampled rows recounted")


def check_prefix(
    example: Example,
    origins: Choice,
    scores: dict[int, Result],
    selected_words: dict[int, Ask],
) -> None:
    """Strip the example at the last known token before reconstructing each choice."""
    isolated = example._replace(tokens=example.tokens[: example.pivot + 1])
    for group in [
        *origins["all"],
        *origins["literal"],
        *origins["all_replaced"],
    ]:
        for q in group:
            item = selected_words[q]
            if ask(isolated, item.origin, prefix=True) != item:
                raise ValueError("Future needed to reconstruct prefix")
    for mode, alternate in (
        ("all", "selected"),
        ("all_replaced", "replaced"),
    ):
        for options, given in zip(origins[mode], origins[alternate], strict=True):
            best = max(
                100 * scores[k].signed.joint + scores[k].signed.single for k in options
            )
            wanted = [
                k
                for k in options
                if 100 * scores[k].signed.joint + scores[k].signed.single == best
            ]
            if given != wanted:
                raise ValueError("Unexpected choice from visible columns")


def compare_summary(counts: dict[tuple[str, str], Counter[int]]) -> None:
    """Compare the reconstructed heads with all assignment totals."""
    with (WORK / "support.txt").open(encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            if row["panel"] == "all" and row["method"] == "joint":
                check = counts.pop((row["source"], row["question"]))
                for k, field in ((1, "wins"), (0, "ties"), (-1, "losses")):
                    if check[k] != int(row[field]):
                        raise ValueError("Wrong sense assignment counts")
    if counts:
        raise ValueError("Missing sense outcomes")


def repeat() -> None:
    """Rebuild choices with the future physically removed from each open item."""
    inventory = material()
    key_by_item = questions()
    selected_words = {v: k for k, v in key_by_item.items()}
    scores = matches()
    labels = decisions()
    counts: defaultdict[tuple[str, str], Counter[int]] = defaultdict(Counter)
    prefixes = 0
    for source, _, t in selected():
        a, b = inventory[t.first], inventory[t.second]
        if t.arm == "continue":
            for i, example in ((t.first, a), (t.second, b)):
                check_prefix(example, labels[i], scores, selected_words)
                prefixes += 1
            continue
        total = 0
        for item, other, orientation in ((a, b, 1), (b, a, -1)):
            y = ask(item, t.y, prefix=False)
            value = scores[key_by_item[y]].signed.joint
            if t.arm == "both":
                z = ask(item, t.z, prefix=False)
                value -= scores[key_by_item[z]].signed.joint
            local = other.tokens[max(0, other.pivot - 6) : other.pivot + 7]
            width = sum(w.isalpha() for w in local) - 1
            total += orientation * value * width * (width - 1)
        counts[(source, t.arm)][int(total > 0) - int(total < 0)] += 1
    compare_summary(counts)
    if prefixes != len(labels):
        raise ValueError("Missing prefix outcomes")
    print(prefixes, "hidden prefixes verified and principal sense counts reproduced")


if __name__ == "__main__":
    offsets = numbers(TRAIN / "records.bin", "Q")
    letters = (TRAIN / "alpha.bin").read_bytes()
    table(offsets, letters)
    recount(offsets, letters)
    repeat()
