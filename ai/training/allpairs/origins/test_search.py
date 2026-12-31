"""Verify the index against literal enumeration on small sentences."""
# ruff: file-ignore[pytest-unittest-assertion]  # Standard library tests.

from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from collections import Counter, defaultdict
from pathlib import Path

TRAIN = [
    ("A", "abababbaba"),
    ("A", "abababbaba"),
    ("A", "acabacaf"),
    ("B", "babbabaac"),
    ("C", "abcacabaea"),
    ("B", "accabbabbc"),
    ("A", "accabbabd"),
    ("D", "bbaaca"),
    ("D", "aeaba"),
    ("F", "a"),
]


def brute(prefix: str) -> tuple[dict[int, str], dict[int, str]]:
    """Scan training sentences independently for each possible Collection."""
    observed: dict[int, str] = {}
    supported: dict[int, str] = {}
    for subset in range(1 << len(prefix)):
        mask = subset << (9 - len(prefix))
        docs: dict[str, set[str]] = defaultdict(set)
        counts: Counter[str] = Counter()
        for doc, row in TRAIN:
            for i, word in enumerate(row):
                if all(
                    not (mask & (256 >> j)) or (i > j and row[i - j - 1] == origin)
                    for j, origin in enumerate(reversed(prefix))
                ):
                    docs[word].add(doc)
                    counts[word] += 1
        if counts:
            observed[mask] = max(counts, key=counts.__getitem__)
        for word, _ in counts.most_common():
            if len(docs[word]) >= 2:
                supported[mask] = word
                break
    return observed, supported


def suffix(table: dict[int, str]) -> int:
    """Generate the legal suffixes from their lengths."""
    return max(mask for mask in table if mask == 512 - (512 >> mask.bit_count()))


def expected(prefix: str) -> list[str]:
    """Compute choices in the writer's output order."""
    observed, first = brute(prefix)
    _, reverse = brute(prefix[:5][::-1] + prefix[5:])
    _, second = brute(prefix + first[max(first)])
    result = [str(len(observed) - 1), str(len(first) - 1)]
    for table, mask in (
        (observed, suffix(observed)),
        (first, 256 if 256 in first else 0),
        (first, suffix(first)),
        (first, max(m for m in first if m % 64 == 0)),
        (first, max(first)),
        (first, max(first, key=lambda m: (m.bit_count(), m))),
        (reverse, max(reverse)),
        (second, suffix(second)),
        (second, max(second)),
    ):
        result.extend([str(mask), table[mask]])
    for old in (suffix(first), max(first)):
        carry = 256 + old // 2
        mask = carry if carry in second else suffix(second)
        result.extend([str(mask), second[mask]])
    result.append(str(int(256 + max(first) // 2 in second)))
    return result


class SearchTest(unittest.TestCase):
    """Exercise duplicates, unknowns, short sentences, ties and carry."""

    def test_all_masks(self) -> None:
        """Compare every rule and both decisions with the direct scan."""
        compiler = shutil.which("g++")
        if not compiler:
            self.skipTest("requires g++")
        queries = [
            "abababba",
            "xxxxxxxx",
            "bbbaabaa",
            "accabbab",
            "aaaxxxxx",
            "acabacab",
        ]
        data = (
            "".join(doc + " " + " ".join(list(row)) + "\n" for doc, row in TRAIN) + "\n"
        )
        data += "".join(
            " ".join(list(q + gold)) + "\n" for q in queries for gold in ("xx", "ab")
        )
        with tempfile.TemporaryDirectory() as path:
            binary = Path(path) / "search"
            subprocess.run(
                [
                    compiler,
                    "-std=c++20",
                    str(Path(__file__).with_name("search.cpp")),
                    "-o",
                    str(binary),
                ],
                check=True,
            )
            lines = subprocess.run(
                [str(binary)], input=data, capture_output=True, text=True, check=True
            ).stdout.splitlines()
        self.assertEqual(len(lines), 2 * len(queries))
        for q, unknown, known in zip(queries, lines[::2], lines[1::2], strict=True):
            self.assertEqual(unknown.split()[2:8], ["0"] * 6)
            wanted = expected(q)
            for line in (unknown, known):
                fields = line.split()
                self.assertEqual(fields[:2] + fields[8:], wanted)
