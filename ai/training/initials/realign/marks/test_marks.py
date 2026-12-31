"""Check the recount on constructed prefixes, ties and paragraph boundaries."""

# ruff: file-ignore[pytest-unittest-assertion]  # Use only unittest.

from __future__ import annotations

import subprocess
import unittest
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.initials.collect import compress
from ai.training.initials.controls import marked
from ai.training.initials.inventory import following
from ai.training.initials.realign.marks.assign import HERE
from ai.training.initials.realign.marks.disjoint import OPPOSITE
from ai.training.initials.realign.marks.readers import agreement
from ai.training.initials.realign.paths import Uses, paths
from ai.training.initials.realign.writing import Gate, propose
from ai.training.initials.write import Choice

SAMPLE = (
    ("", ""),
    ("", "two"),
    ("A and C", "one ! other"),
    ("A and C", "one z"),
    ("B or D", "two z"),
    ("B or D", "one z"),
    ("B or D", "one x"),
    ("B or D", "two z"),
    ("A and . Éast", "x ("),
    ("A and C", "one z"),
    ("A and C", "one ! third"),
    ("A B C D E F G H I J", "."),
)


def reference() -> list[str]:
    """Compute winners by literal Python counts without sharing identical openings."""
    result = []
    for i, skip in enumerate(({"A", "."}, {"and", "."}, {"and", "A", "."})):
        groups: dict[str, list[tuple[str, ...]]] = defaultdict(list)
        for prefix, text in SAMPLE:
            groups[marked(tuple(prefix.split()), skip)].append(tuple(text.split()))
        for key, answers in groups.items():
            fields = [str(i), key, str(len(answers))]
            for n in (1, 2):
                counts = Counter(following(s, n) for s in answers)
                highest = max(counts.values())
                fields.extend(
                    (str(highest), min(s for s, c in counts.items() if c == highest))
                )
            result.append("\t".join(fields))
    return sorted(result)


class Checks(unittest.TestCase):
    """Test the independent tally and the two different uses of initials."""

    def test_reassign(self) -> None:
        """Show a shift of omission while the observed abbreviation remains unchanged."""
        prior = ("National", "Aeronautics", "and", "Space", "Administration")
        next_prior = ("National", "Research", "and", "Space", "Administration")
        nearest, earlier = paths(prior, "NASA")
        self.assertEqual((nearest, earlier), ("10111", "11011"))
        self.assertEqual(compress(prior, nearest), compress(prior, earlier))
        old, new = Uses(), Uses()
        for _ in range(10):
            old.add(prior, nearest)
            new.add(prior, earlier)
        self.assertEqual(old.markers(), {"Aeronautics"})
        self.assertEqual(new.markers(), {"and"})
        self.assertNotEqual(
            marked(prior, old.markers()), marked(next_prior, old.markers())
        )
        self.assertEqual(
            marked(prior, new.markers()), marked(next_prior, new.markers())
        )
        self.assertEqual(compress(next_prior, earlier), "NRSA")

    def test_denominator(self) -> None:
        """An equal share or a disallowed ending cannot trigger Prefer."""
        used = Gate(Choice(12, 3, "x"), allowed=True)
        barred = Gate(Choice(12, 3, "x y"), allowed=False)
        prior = ("Open", "Call")
        pattern = Choice(5, 5, "11")
        self.assertEqual(propose(prior, pattern, 20, used, barred).compact(), "OC0000")
        self.assertEqual(propose(prior, pattern, 19, used, barred).compact(), "OC1110")

    def test_agreement(self) -> None:
        """Map a definite joint reading to a mask relative to the mark."""
        self.assertEqual(agreement("4579", "4579"), "110101")
        self.assertEqual(agreement("57", "57"), "")
        self.assertEqual(agreement("49", "59"), "")
        self.assertEqual(agreement("?", "?"), "")
        self.assertEqual(agreement("-", "-"), "")

    def test_partition(self) -> None:
        """Keep the two held-out group coordinates independent of the source."""
        for group, opposite in OPPOSITE.items():
            self.assertEqual(OPPOSITE[opposite], group)
            self.assertNotEqual(group[0], opposite[0])
            self.assertNotEqual(group[1], opposite[1])

    def test_recount(self) -> None:
        """Compare the streaming counter to the Python definition."""
        HERE.mkdir(exist_ok=True, parents=True)
        with TemporaryDirectory(dir=HERE) as temp:
            exe = Path(temp) / "counter"
            source = Path(__file__).with_name("recount.cpp")
            subprocess.run(["g++", "-std=c++20", source, "-o", exe], check=True)
            signs = Path(temp) / "signs.tsv"
            signs.write_text("A\t5\nand\t6\n.\t7\n", encoding="utf-8")
            sample = "".join(f"0\t0\t{p}\t{r}\n" for p, r in SAMPLE)
            emitted = subprocess.run(
                [exe, signs], input=sample, text=True, capture_output=True, check=True
            )
            lines = "".join(sorted(emitted.stdout.splitlines(keepends=True)))
            result = subprocess.run(
                [exe], input=lines, text=True, capture_output=True, check=True
            )
            self.assertEqual(sorted(result.stdout.splitlines()), reference())
