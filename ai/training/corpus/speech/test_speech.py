"""Check turn boundaries, source comparisons and overlap on invented data."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]  # Use the standard library.

from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.completion.index import Index, build
from ai.training.corpus.speech.overlap import scan
from ai.training.corpus.speech.prepare import ARCHIVE, EXT, archive, records, turns
from ai.training.corpus.speech.verify import Check, check_roles, check_text, digest

DAY = "2016-09-20-lords"
MEETING = f"""<TEI xmlns="http://www.tei-c.org/ns/1.0" xml:id="ParlaMint-GB_{DAY}">
  <measure unit="speeches" quantity="4"/>
  <text><body>
    <div type="commentSection"><head>Empty</head><note>Omit this</note></div>
    <div type="debateSection">
      <head>Fruit &amp; supply</head>
      <u xml:id="a" ana="#regular topic:unused" who="#A">
        <seg>Who\u2019s asking?</seg><seg>Pat?</seg>
      </u>
      <u xml:id="b" ana="#chair" who="#B"><seg>Yes.</seg></u>
      <note>Omit this too</note>
      <u xml:id="c" ana="#regular"><seg>Well.</seg></u>
    </div>
    <div type="debateSection">
      <head>Next</head>
      <u xml:id="d" ana="#regular" who="#A"><seg>Well.</seg></u>
    </div>
  </body></text>
</TEI>"""


class SpeechTest(unittest.TestCase):
    """Use a local fixture with an interruption and a missing speaker."""

    def test_boundaries(self) -> None:
        """Keep repeated turns, skip editorial text and isolate role labels."""
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / DAY
            path.write_text(MEETING, encoding="utf-8")
            rows = list(records(path, {}))
            for column, ext in enumerate(EXT):
                (root / f"train.{ext}").write_text(
                    "\n".join(row[column] for row in rows) + "\n", encoding="utf-8"
                )
            data = list(turns("train", root))
            self.assertEqual(
                [t.speaker for t in data], ["s0001", "s0002", "-", "s0001"]
            )
            self.assertEqual([t.gap for t in data], [True, False, True, True])
            self.assertEqual([t.row for t in data], [0, 1, 2, 3])
            self.assertEqual(data[0].words, ("Who's", "asking", "?", "Pat", "?"))
            self.assertEqual(data[0].segments, 2)
            self.assertEqual(data[0].debate, DAY + ".0002")
            self.assertEqual(data[3].debate, DAY + ".0003")
            self.assertEqual(data[2].words, data[3].words)
            self.assertEqual(rows[0][-1], "a\tregular\tdebateSection\tFruit & supply")
            (root / "train.ids").write_text("wrong\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "inconsistent metadata"):
                list(turns("train", root))

    def test_cached_download(self) -> None:
        """Reject mismatching cached bytes before reading compressed data."""
        with TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path / ARCHIVE).write_bytes(b"unexpected archive")
            with self.assertRaisesRegex(ValueError, "Unexpected archive"):
                archive(path)

    def test_alternate_exports(self) -> None:
        """Detect altered case and a speaker change in the independent export."""
        t = Check(digest("Well ."), "s0001", "regular")
        check_text([b"a\tWell.\n"], {"a": t})
        with self.assertRaisesRegex(ValueError, "Text disagreement"):
            check_text([b"a\twell.\n"], {"a": t})
        header = b"ID\tSpeaker_role\tSpeaker_ID\n"
        first = b"a\tRegular\tA\n"
        second = b"b\tRegular\tB\n"
        with self.assertRaisesRegex(ValueError, "Speaker or role disagreement"):
            check_roles([header, first, second], {"a": t, "b": t}, {})

    def test_overlap(self) -> None:
        """Catch whole or long shared turns without matching across two turns."""
        with TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            root = Path(tmp)
            words = [str(i) for i in range(32)]
            complete = " ".join(words)
            train = root / "train.txt"
            train.write_text(f"Yes .\nHere {complete} .\n", encoding="utf-8")
            build(train, root / "index")
            queries = ["yes .", "yes . Here", " ".join(words[1:]), complete + " end"]
            (root / "dev.txt").write_text("\n".join(queries) + "\n", encoding="utf-8")
            scan(Index(root / "index"), "dev", root)
            self.assertEqual(
                (root / "dev.overlap.tsv").read_text(encoding="utf-8"),
                "0\t2\t1\t0\t0\t0\n3\t32\t0\t0\t1\t1\n",
            )
