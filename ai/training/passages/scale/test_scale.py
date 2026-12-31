"""Validate optimized training and local counts against direct alignments."""

# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import itertools
import subprocess
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.completion.index import Index, build
from ai.training.passages.run import History, Match, agree, frame, restrict, winners
from ai.training.passages.run import Index as Direct
from ai.training.passages.scale.history import Histories, Visible, keys
from ai.training.passages.scale.prepare import END, Row, Scale, write_requests
from ai.training.passages.scale.run import METHODS, Local, Profile, Training, predict

if TYPE_CHECKING:
    from ai.training.passages.scale.prepare import Request

WORDS = ("", "a", "b", "c", ".", "unknown")
LINES = [
    "a b .",
    "a",
    "b a c . b",
    "a b a a c",
    "b b . c . a",
    "c a c a a",
    "a a a . a a",
]
FRAMES = list(itertools.product(WORDS, WORDS, WORDS, WORDS))
PREFIXES = [(a, left, "", "") for a, left in itertools.product(WORDS, repeat=2)]


def open_counts(lines: list[list[str]], a: str, left: str) -> Match:
    """Count every target preceded by the desired origins."""
    pairs: Counter[str] = Counter()
    singles: Counter[str] = Counter()
    if not left:
        return Match()
    for words in lines:
        for j in range(1, len(words)):
            if words[j] and words[j - 1] == left:
                singles[words[j]] += 1
                if a and j >= 2 and words[j - 2] == a:
                    pairs[words[j]] += 1
    if pairs:
        return Match((2, 1), pairs)
    return Match((1, 1), singles) if singles else Match()


class ScaleTest(unittest.TestCase):
    """All methods use counts at the strongest observed alignment."""

    def test_collector(self) -> None:
        """Compare every 4-origin pattern, including duplicates and absent words."""
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            binary = root / "collect"
            subprocess.run(
                [
                    "g++",
                    "-std=c++20",
                    "-O2",
                    "-Wall",
                    "-Wextra",
                    "-Werror",
                    Path(__file__).with_name("collect.cpp"),
                    "-o",
                    binary,
                ],
                check=True,
            )
            text = root / "train.txt"
            text.write_text("\n".join(LINES) + "\n", encoding="utf-8")
            build(text, root / "index")
            index = Index(root / "index")
            steps = [
                Scale(j, j, index.starts[j] - j - 2, index.starts[j])
                for j in range(1, len(LINES) + 1)
            ]
            queries: list[Request] = [(False, q) for q in FRAMES]
            queries.extend((True, q) for q in PREFIXES)
            requests = {q: i for i, q in enumerate(queries)}
            write_requests(root, index, steps, requests)
            subprocess.run([binary, root / "index", root], check=True)
            train = Training(root, index, steps, requests)
            direct = Direct()
            seen: list[list[str]] = []
            for j, text_line in enumerate(LINES):
                direct.add(text_line.split(), j)
                seen.append([*text_line.split(), END])
                expected = Counter(itertools.chain.from_iterable(seen))
                for word in (*WORDS[1:], END):
                    self.assertEqual(train.frequency(j, word), expected[word])
                for q in FRAMES:
                    self.assertEqual(
                        train.profile(j, (False, q)).match, direct.align(q)[0], (q, j)
                    )
                for q in PREFIXES:
                    self.assertEqual(
                        train.profile(j, (True, q)).match,
                        open_counts(seen, *q[:2]),
                        (q, j),
                    )

    def test_visible(self) -> None:
        """Compare masked row and passage counts with independent scans."""
        direct = Direct()
        visible = Visible(
            {k for q in FRAMES for k in keys(q, prefix=False) if all(k)}, any_mass=False
        )
        opened = Visible(
            {k for q in PREFIXES for k in keys(q, prefix=True) if all(k)}, any_mass=True
        )
        seen: list[list[str]] = []
        for i, line in enumerate(LINES):
            words = line.split()
            words[i % len(words)] = ""
            direct.add(words, i)
            visible.add(words, i)
            seen.append([*words, END if i % 3 else ""])
            opened.add(seen[-1], i)
            self.assertEqual(visible.seen, direct.frequency)
            for q in FRAMES:
                self.assertEqual(
                    visible.align(q, i + 1), direct.align(q, start=i - 1), (q, i)
                )
            for q in PREFIXES:
                self.assertEqual(
                    opened.align(q, i + 1),
                    (open_counts(seen, *q[:2]), open_counts(seen[-2:], *q[:2])),
                )

    def test_independent_masks(self) -> None:
        """No right cue or answer enters a prefix. Neither history fills holes."""
        row = Row(1, "d", ["a", "b", "c", "d", ".", "e"], 2, 6)
        self.assertEqual(
            dict(row.requests()),
            {
                "blank": (False, ("a", "b", "d", ".")),
                "left": (False, ("a", "b", "", "")),
                "open": (True, (".", "e", "", "")),
            },
        )
        for flag in (False, True):
            data = Histories([row], any_mass=flag)
            data.advance(row, ("decoy", row.words))
            self.assertEqual(data.document.seen["c"], int(flag))
            self.assertEqual(data.document.seen[END], 0)
            self.assertEqual(data.document.seen, data.shuffled.seen)
        changed = Row(1, "d", ["a", "b", "other", "x", "y", "z"], 2, 2)
        self.assertEqual(dict(row.requests())["left"], dict(changed.requests())["left"])
        self.assertEqual(dict(changed.requests())["open"], (True, ("a", "b", "", "")))

    def test_rules(self) -> None:
        """Match the original passage rules including both controls."""
        train = Direct()
        history = History(width=2)
        probe = Row(0, "d", ["a", "b", "c", "a", "a", "."], 2, None)
        local = Histories([probe], any_mass=False)
        for i, line in enumerate(LINES):
            train.add(line.split(), i)
            words = line.split()
            blank = i % len(words)
            row = Row(i, "d", words, blank, None)
            local.advance(row, ("d", line.split()))
            masked = words.copy()
            masked[blank] = ""
            history.add(masked, i, ("d", line.split()))
            q = frame(probe.words, 2)
            match = train.align(q)[0]
            profile = Profile(match, winners(match.counts))
            full = Local.at(local.document, q, i + 1)
            _, picks = predict(
                profile,
                full,
                Local.at(local.shuffled, q, i + 1),
                Local.at(local.unrelated, q, i + 1),
            )
            original = history.predict(train, q, i + 1)
            self.assertEqual(picks, tuple(original[k] for k in METHODS))
            self.assertEqual(profile.narrow(full.seen), restrict(match, full.seen))
            self.assertEqual(
                full.agreement(profile),
                agree(match, *history.document.align(q, i - 1), full.seen),
            )
