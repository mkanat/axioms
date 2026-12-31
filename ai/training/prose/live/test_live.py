# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Small, offline examples with known answers independent of the English corpora."""

from __future__ import annotations

import io
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override

from ai.training.prose.live.engine import Reader
from ai.training.prose.live.local import local
from ai.training.prose.live.write import Length, explain, write


class Demo(unittest.TestCase):
    """Verify transfer, boundaries and free writing through the public reader."""

    reader: ClassVar[Reader]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Plant three distinct witnesses for a transfer and a common tied ending."""
        base = Path(cls.enterClassContext(TemporaryDirectory()))
        files = []
        # Padding gives two occurrences of a name in 7,000 positions. Each
        # document has a different name but the same earlier and later slots.
        for i, name in enumerate(("Orzel", "Zelin", "Kepdar")):
            path = base / str(i)
            path.write_text(
                f"The station at {name} was open. In the evening {name} was closed to visitors.\n"
                f"The color was {'red' if i else 'green'}.\n"
                "Silver!\n" + "Filler filler filler filler.\n" * 470,
                encoding="utf-8",
            )
            files.append(path)
        with redirect_stderr(io.StringIO()):
            local(files, base)
        cls.reader = cls.enterClassContext(Reader(prepared=base))

    def test_names(self) -> None:
        """One-to-one case-folded lookup for new spellings and punctuation."""
        n = self.reader.names
        a, b, c, d = n.encode("ß SS § ¶")
        self.assertEqual(a, b)
        self.assertGreaterEqual(a, n.known)
        self.assertEqual(n.letters[a], 1)
        self.assertEqual(n.letters[c], 0)
        self.assertNotEqual(c, d)
        self.assertEqual(n.show((a, c, d)), "ss § ¶")
        self.assertEqual(n.number("GREEN"), n.number("green"))

    def test_literal(self) -> None:
        """The earliest reply loses to support from two other documents."""
        r = self.reader
        e = r.inspect(r.names.encode("the color was"))
        self.assertEqual(e.one, e.three)
        self.assertEqual(
            (e.one.width, e.one.sites, e.one.pages, e.one.votes), (3, 3, 3, 2)
        )
        self.assertEqual(r.names.show(r.decide(e, "one").reply), "red . <End>")
        self.assertIn("file 2,", r.sources.locate(e.one.whole))

    def test_return(self) -> None:
        """The recipient width can differ from every donor's, shifting later words."""
        r = self.reader
        prefix = r.names.encode("The station at New Keled was open. In the evening")
        draft = write(r, prefix, "return")
        report = explain(r, draft.steps[0])
        self.assertEqual(r.names.show(draft.words), "new keled was closed to visitors")
        self.assertEqual(report["donor"], "orzel was closed to visitors .")
        self.assertEqual(report["via"], "return")
        self.assertIn("3/3", str(report["decision"]))
        for rule in (
            "supported",
            "return_col",
            "supported_col",
            "confirmed",
            "confirmed_col",
        ):
            self.assertEqual(write(r, prefix, rule).words, draft.words)

    def test_positions(self) -> None:
        """A changed left neighbor blocks the previously allowed return."""
        r = self.reader
        e = r.inspect(
            r.names.encode("The station near Solein was open. In the evening")
        )
        self.assertFalse(e.ballots)
        self.assertEqual(r.decide(e, "return"), r.decide(e, "one"))

    def test_follow(self) -> None:
        """Reopen on one's own words and distinguish abstention from End."""
        r = self.reader
        for stride in (1, 6):
            d = write(r, r.names.encode("Silver"), "one", length=Length(12, stride))
            self.assertEqual((r.names.show(d.words), d.stop), ("!", "End"))
            self.assertEqual(len(d.steps), 2 if stride == 1 else 1)
        d = write(r, r.names.encode("silver!"), "return")
        self.assertEqual((d.words, d.stop), ((), "End"))
        d = write(r, r.names.encode("Didomid"), "one")
        self.assertEqual((d.words, d.stop), ((), "abstain"))

    def test_article(self) -> None:
        """Only visible earlier text can place an unknown spelling used there."""
        r = self.reader
        prompt = r.names.encode("Beyond the city of Palit")
        earlier = (r.names.encode("Beyond the city of Palit lay the sea."),)
        self.assertFalse(write(r, prompt, "one").words)
        d = write(r, prompt, "history", earlier=earlier)
        self.assertEqual((r.names.show(d.words), d.stop), ("lay the sea .", "End"))
        self.assertEqual(d.steps[0].decision.via, "earlier")

    def test_invalid(self) -> None:
        """Reject a missing origin or any internal End before sending IDs."""
        for invalid in ((), (0,), (1, 0, 2), (-1,)):
            with self.assertRaises(ValueError):
                self.reader.inspect(invalid)
        with self.assertRaises(ValueError):
            write(self.reader, (1,), "one", length=Length(0))
        with self.assertRaises(ValueError):
            self.reader.sources.locate(0)
