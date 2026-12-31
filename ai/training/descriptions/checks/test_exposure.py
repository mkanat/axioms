# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Test exact exposure and visible-prefix extraction on small fixtures."""

from __future__ import annotations

import itertools
import subprocess
import unittest
from array import array
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override

from ai.training.completion.index import build
from ai.training.descriptions.checks.controls import (
    ROW,
    RULES,
    compile_controls,
    description,
    inputs,
    vote,
)
from ai.training.descriptions.checks.exposure import Seen, present
from ai.training.descriptions.checks.inventory import Found
from ai.training.descriptions.checks.prepare import build_index
from ai.training.descriptions.checks.replay import Recheck, alphabet, compile_replay
from ai.training.descriptions.checks.requests import Request, blank, fields, prefix

LABELS = (
    "A b",
    "",
    "a B",
    "a b c",
    "B A",
    "c b c",
    "A",
    "ß",
    "S s",
    "a b c c b",
    "a b c c b",
)
PARAGRAPHS = ("D B", "A a", "B a D", "SS", "a A b", *(80 * ["c a b c A"]), "a b c d")


class TestExposure(unittest.TestCase):
    """Compare all short strings against independent enumeration."""

    source: ClassVar[Seen]
    labels: ClassVar[Path]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Build the normal training tables in a temporary directory."""
        base = Path(cls.enterClassContext(TemporaryDirectory()))
        labels, prose = base / "descriptions", base / "prose"
        cls.labels = labels
        raw = base / "source"
        raw.write_text("\n".join(LABELS) + "\n", encoding="utf-8")
        build_index(raw, labels)
        raw.write_text("\n".join(PARAGRAPHS) + "\n", encoding="utf-8")
        build(raw, prose)
        cls.source = Seen(labels=labels, paragraphs=prose)

    def test_intervals(self) -> None:
        """Check exposure and origin on every possible interval up to length five."""
        c: Counter[tuple[str, ...]] = Counter(
            tuple(s.casefold().split()) for s in LABELS
        )
        for index, rows in (
            (self.source.description, LABELS),
            (self.source.prose, PARAGRAPHS),
        ):
            all_sites: dict[tuple[str, ...], set[tuple[int, int]]] = {}
            for r, line in enumerate(rows):
                words = tuple(line.casefold().split())
                for i in range(len(words)):
                    for stop in range(i + 1, len(words) + 1):
                        all_sites.setdefault(words[i:stop], set()).add((r, i))
            for width in range(1, 6):
                for q in itertools.product(
                    ("a", "b", "c", "d", "ss", "x"), repeat=width
                ):
                    w = index.find(q)
                    self.assertEqual(bool(w), q in all_sites, q)
                    if index is self.source.description:
                        self.assertEqual(self.source.count(q), c[q], q)
                    if w:
                        row = index.row(w)
                        self.assertIn((row, w - index.starts[row]), all_sites[q], q)

    def test_distinctions(self) -> None:
        """A word without earlier witnesses and a phrase straddling rows both fail."""
        s = self.source
        self.assertTrue(s.observe(("A", "S")).new())
        self.assertFalse(s.observe(("B", "C")).new())
        self.assertTrue(s.prose.contains(("ß",)))
        self.assertEqual(s.count(("ß",)), 1)
        self.assertFalse(s.prose.contains(("B", "A", "A")))
        self.assertFalse(s.prose.contains(("ab",)))
        self.assertEqual(s.count(()), 0)
        self.assertFalse(s.description.contains(()))
        with self.assertRaises(ValueError):
            s.observe(())
        self.assertTrue(present(("q", "r"), ("p", "q", "r")))
        self.assertFalse(present((), ("p", "q", "r")))

    def test_controls(self) -> None:
        """Recompute all nine training votes with ordinary ordered counters."""
        base = Path(self.enterContext(TemporaryDirectory()))
        train, held = base / "train", base / "q"
        rows = (
            "d b .",
            "d c .",
            "e a",
            "d B .",
            "d c .",
            "e x c !",
            "x x b .",
            "ß",
            "",
            "d h b .",
            "d y b .",
        )
        tests = (*rows, "SS", "d h", "q", "d w b .", "q x c .", ".", "!", "")
        train.write_text("\n".join(rows) + "\n", encoding="utf-8")
        held.write_text("\n".join(tests) + "\n", encoding="utf-8")
        self.assertEqual(inputs(train, held, base, pilot=False), len(tests))
        vote(compile_controls(base), self.labels, base)

        def keys(s: str) -> tuple[object, ...]:
            w = s.casefold().split()
            letter = next((t for t in reversed(w) if t.isalpha()), "")
            return (
                "*",
                len(w),
                w[:1],
                w[-1:],
                letter,
                w[:2],
                w[-2:],
                (w[:1], letter),
                (w[:1], letter, len(w)),
            )

        output = ROW.iter_unpack((base / "choices").read_bytes())
        for query, chosen in zip(tests, output, strict=True):
            expected: list[str] = []
            for i, back in enumerate((0, 0, 0, 0, 0, 2, 4, 4, 7)):
                votes = Counter(
                    y.casefold()
                    for x, y in zip(rows, LABELS, strict=True)
                    if x and y and keys(x)[i] == keys(query)[i]
                )
                expected.append(votes.most_common(1)[0][0] if votes else expected[back])
            for rule, p, wanted in zip(RULES, chosen, expected, strict=True):
                self.assertEqual(
                    description(self.source.description, p), wanted, (rule, query)
                )

    def test_replay(self) -> None:
        """A direct scan catches wrong positives, missing matches and wrong counts."""
        root = Path(self.enterContext(TemporaryDirectory()))
        program = compile_replay(root)
        checks = Recheck()
        para = " x b "
        for text in ("a b", "a b c", "b x", "c c c", "a a a", "b", "ss"):
            key = tuple(text.split())
            seen = self.source.observe(key)
            checks.add(key, Found(*seen, int(text == "b")), para)
        train = root / "labels"
        train.write_text("\n".join(LABELS) + "\n", encoding="utf-8")
        checks.counts(train)
        train.write_text("a\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            checks.counts(train)
        probe = root / "query"
        checks.export(probe, 1)
        cmd = [program, self.labels, probe]
        subprocess.run(cmd, check=True, capture_output=True)
        for line in ("0\ta b", "2\tb a", "2\tx"):
            probe.write_text(line + "\n", encoding="utf-8")
            with self.assertRaises(subprocess.CalledProcessError):
                subprocess.run(cmd, check=True, capture_output=True)
        self.projection(root, program)
        with self.assertRaises(ValueError):
            checks.add(("b",), Found(0, 0, 0, 0), para)
        with self.assertRaises(ValueError):
            checks.add(("b",), Found(0, 0, 0, 1), para)

    def projection(self, root: Path, program: Path) -> None:
        """Filter digits and punctuation without ever joining two rows."""
        vocab = ("", "a", "b", "c", "1", "!", "a1")
        rows = ("a ! b 1 ! a1 b", "c", "1 !", "", "c a 1 b 1 a", "! c a b a")
        text = [0, 0]
        expected: dict[str, int] = {}
        for row in rows:
            words = []
            for item in row.split():
                if item.isalpha():
                    words.append((item, len(text)))
                text.append(vocab.index(item))
            text.append(0)
            for i, (_, origin) in enumerate(words):
                for j in range(i + 1, len(words) + 1):
                    key = " ".join(w for w, _ in words[i:j])
                    expected.setdefault(key, origin)
        counts = [0, 0]
        for i in range(1, len(vocab)):
            counts.append(counts[-1] + text.count(i))
        (root / "words").write_text("\n".join(vocab) + "\n", encoding="utf-8")
        (root / "counts").write_bytes(array("I", counts).tobytes())
        (root / "text").write_bytes(array("I", text).tobytes())
        alphabet(root, root / "mask")
        forms = [
            " ".join(q)
            for k in range(1, 5)
            for q in itertools.product(("a", "b", "c", "z"), repeat=k)
        ]
        checks = Recheck()
        checks.add(("a",), Found(0, 2, 0, 0), " ")
        checks.add(("a", "c"), Found(0, 0, 0, 0), " ")
        checks.export(root / "forms", 1, forms)
        subprocess.run(
            [program, root, root / "forms", root / "mask", root / "out"],
            check=True,
            capture_output=True,
        )
        actual = map(int, (root / "out").read_text(encoding="ascii").splitlines())
        self.assertEqual(list(actual), [expected.get(key, 0) for key in forms])


class TestRequests(unittest.TestCase):
    """Keep all missing positions in the appropriate roster."""

    def test_coverage(self) -> None:
        """All paragraphs are independent requests, with or without a label."""
        base = Path(self.enterContext(TemporaryDirectory()))
        prompts, labels = base / "p", base / "y"
        prompts.write_text("One .\nTwo .\n\n", encoding="utf-8")
        rows = list(blank(prompts))
        self.assertEqual(
            rows, [Request(0, "One .", ()), Request(1, "Two .", ()), Request(2, "", ())]
        )
        self.assertEqual(rows[2].line(), "2\t0\t\t\n")
        labels.write_text("\nTwo words\nThree\n", encoding="utf-8")
        self.assertEqual(
            [p.line() for p in prefix(prompts, labels)],
            ["1\t1\tTwo .\tTwo\n", "1\t2\tTwo .\tTwo words\n", "2\t1\t\tThree\n"],
        )
        labels.write_text("No\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            list(prefix(prompts, labels))
        with self.assertRaises(ValueError):
            fields("Two  words")
