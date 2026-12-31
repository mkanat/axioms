# ruff: file-ignore[pytest-unittest-assertion]
"""Construct and follow observed movements with no evaluation directory."""

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override

from ai.training.prose.live.engine import Reader
from ai.training.prose.live.local import local
from ai.training.prose.returns.shorter.handoff import write
from ai.training.prose.returns.shorter.run import directory


class TestHandoff(unittest.TestCase):
    """Keep the same two extra names while changing agreement after the return."""

    reader: ClassVar[Reader]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Prepare three small training articles and a frequency filler."""
        temp = TemporaryDirectory(dir=directory(pilot=True))
        cls.addClassCleanup(temp.cleanup)
        base = Path(temp.name)
        files = []
        for i, word in enumerate(("hawk", "elk", "otter")):
            article = base / str(i)
            ending = "under a" if not i else "by each"
            rows = []
            for last in ("sky", "cloud", "hill"):
                one = "every"
                two = "single"
                if i == 2 and last == "cloud":
                    one = "each"
                if i == 2 and last == "hill":
                    two = "second"
                rows.append(
                    f"they call {word} today {ending} clear blue {last} home for {word} near us {one} {two} day at noon ."
                )
            if i:
                rows.append(
                    f"we saw {word} on calm blue sea then came {word} again here tomorrow ."
                )
            else:
                rows.extend(
                    (
                        "they joined bird on calm blue sea lightning .",
                        ("the " * 62000).strip(),
                    )
                )
            article.write_text("\n".join(rows) + "\n", encoding="utf-8")
            files.append(article)
        local(files, base)
        cls.reader = Reader(prepared=base)
        cls.addClassCleanup(cls.reader.stack.close)

    def test_longer(self) -> None:
        """Confirm a proposed nonliteral answer and hand it back after seven."""
        reader = self.reader
        prompt = reader.names.encode("we call red birch today under a clear blue sky")
        e = reader.inspect(prompt)
        self.assertEqual(reader.decide(e, "confirmed").via, "one")
        draft = write(reader, prompt)
        self.assertEqual(
            reader.names.show(draft.steps[0].taken), "home for red birch near us every"
        )
        self.assertEqual(draft.steps[0].decision.via, "verify_3")
        self.assertEqual(draft.steps[1].evidence.prompt, prompt + draft.steps[0].taken)
        self.assertEqual(draft.stop, "End")
        self.assertEqual(
            reader.names.show(draft.words),
            "home for red birch near us every single day at noon .",
        )

    def test_interruption(self) -> None:
        """A disagreement on position seven or eight separates the three choices."""
        reader = self.reader
        for word, allowed in (("sky", (0, 3, 12)), ("cloud", (0,)), ("hill", (0, 3))):
            e = reader.inspect(
                reader.names.encode(
                    f"we call red birch today under a clear blue {word}"
                )
            )
            accepted = tuple(
                n for n in (0, 3, 12) if reader.shorter.offer(e, through=n)
            )
            self.assertEqual(allowed, accepted)

    def test_new(self) -> None:
        """Let the shorter origin use part of the discarded position."""
        reader = self.reader
        prompt = reader.names.encode("we saw blue bird on calm blue sea")
        e = reader.inspect(prompt)
        self.assertEqual((e.one.width, e.three.width), (5, 4))
        self.assertEqual(reader.decide(e, "confirmed").via, "one")
        first = write(reader, prompt, through=12)
        self.assertEqual(first.steps[0].decision.via, "verify_12")
        self.assertEqual(
            reader.names.show(first.words), "then came blue bird again here tomorrow ."
        )
        self.assertEqual(first.stop, "End")
