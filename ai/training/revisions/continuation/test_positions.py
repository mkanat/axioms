# ruff: file-ignore[pytest-unittest-assertion]
"""Run the forecasting path with short examples, without any downloaded corpus."""

from __future__ import annotations

import csv
import subprocess
import unittest
from array import array
from io import StringIO
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import ClassVar, override

from ai.training.revisions.continuation.graph import inputs
from ai.training.revisions.continuation.masked import OUTCOME, replies
from ai.training.revisions.continuation.novel import DRAFT, draft_text
from ai.training.revisions.continuation.prepare import encode
from ai.training.revisions.continuation.run import (
    compile_cpp,
    drafts,
    issue,
    train,
    unknowns,
)
from ai.training.revisions.continuation.tables import MISSING, Names, Written, pad


def pair(i: int, a: str, b: str) -> str:
    """Make a pair with arbitrary labels reserved for auditing."""
    return f"{i}\t{200 + i}\t{300 + i}\t{400 + i}\t{a}\t{b}\n"


class Cases(unittest.TestCase):
    """Verify alignment counts, exchanges and their use at unseen cuts."""

    root: ClassVar[Path]
    records: ClassVar[Written]
    names: ClassVar[Names]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Build a tiny independent index and issue proposals."""
        cls.root = Path(cls.enterClassContext(TemporaryDirectory()))
        training = [
            pair(
                i,
                f"the road crosses the valley near {town} .",
                f"the road crosses the upper valley near {town} .",
            )
            for i, town in enumerate(["oak hill", "west field", "kingston"], 1)
        ]
        training.extend(
            [
                pair(4, "a brown fox rests alone .", "a gray fox rests alone ."),
                pair(5, "the gray fox jumped .", "the silver fox jumped ."),
            ]
        )
        for i, town in enumerate(("central park", "north point", "south field"), 20):
            training.append(
                pair(
                    i,
                    f"bright anchor valley near {town} .",
                    f"bright silver alpha beta gamma delta anchor upper valley near {town} .",
                )
            )
        past = "the road crosses the valley near pine ridge ."
        opening = "the road crosses the upper"
        dev = [
            pair(6, past, opening + " valley near pine ridge ."),
            pair(7, past, opening),
            pair(8, past, opening + " castle gates are heavily guarded by soldiers ."),
            pair(9, "a brown fox talks .", "a silver fox talks ."),
            pair(10, "one two three four five six", "one two three four five six"),
            pair(11, "x", "x"),
            pair(12, "x", "y"),
            pair(
                13,
                "bright anchor valley near pine ridge .",
                "bright silver alpha beta gamma delta anchor upper valley near pine ridge .",
            ),
        ]
        for k in range(1, 4):
            noun = "grove" if k & 2 else "valley"
            inserted = "upland" if k & 1 else "upper"
            dev.append(
                pair(
                    13 + k,
                    past.replace("valley", noun),
                    f"the road crosses the {inserted} {noun} near pine ridge .",
                )
            )
        encode(cls.root, "train", training)
        encode(cls.root, "dev", dev)
        train(cls.root)
        issue(cls.root, "dev")
        drafts(cls.root, "dev")
        unknowns(cls.root, "dev")
        cls.records = Written(cls.root / "dev")
        cls.names = Names(cls.root / "dev")

    def test_brute(self) -> None:
        """Check alignments and votes against small exhaustive searches."""
        subprocess.run([compile_cpp(self.root, "check")], check=True)

    def test_unknown(self) -> None:
        """Unknown words preserve identity and remain different from zero."""
        r = self.records
        a = r.old.row(5)[0]
        self.assertGreaterEqual(a, self.names.known)
        self.assertEqual(a, r.current.row(5)[0])
        self.assertNotEqual(a, r.current.row(6)[0])
        self.assertEqual(r.answer(r.offsets[5], "base"), (0,) * 6)
        self.assertEqual(r.answer(r.offsets[5], "literal"), (MISSING,) * 6)

    def test_old_position(self) -> None:
        """A proposal contains two recipient names absent from all training."""
        r = self.records.full(4)
        self.assertEqual(r.data.gap, 1)
        self.assertEqual(r.data.anchor, 4)
        self.assertEqual(r.data.n1, 3)
        self.assertEqual(r.data.n3, 3)
        self.assertEqual(r.data.resume, 0)
        self.assertEqual(r.data.before, 0)
        self.assertEqual(
            self.names.show(r.responses["marked"]), "valley near pine ridge ."
        )
        self.assertEqual(self.names.show(r.responses["raw"]), "valley near oak hill .")
        self.assertEqual(self.names.show(r.responses["displaced"]), "near pine ridge .")

    def test_change_suffix(self) -> None:
        """Removing or replacing the entire hidden suffix leaves all replies fixed."""
        r = self.records
        for i in range(5):
            self.assertEqual(r.full(i), r.full(r.offsets[1] + i))
            self.assertEqual(r.full(i), r.full(r.offsets[2] + i))

    def test_unchanged(self) -> None:
        """All old placements agree when the whole visible prefix is exact."""
        r = self.records
        for i in range(r.offsets[4], r.offsets[5]):
            self.assertEqual(r.record(i).state, 0)
            self.assertEqual(r.answer(i, "absolute"), r.answer(i, "base"))

    def test_indirect(self) -> None:
        """Two different pages permit the reciprocal suggestion via gray."""
        n = self.records.offsets[3] + 1
        evidence = next(
            item for item in inputs(self.root / "dev", self.records) if item.n == n
        )
        self.assertFalse(evidence.decisions["direct"])
        self.assertEqual(evidence.decisions["pivots"], 1)
        self.assertEqual(evidence.decisions["placed"], 1)
        self.assertEqual(evidence.decisions["shared"], 1)
        self.assertFalse(evidence.decisions["double"])
        self.assertFalse(evidence.decisions["unrelated"])

    def test_second(self) -> None:
        """A second use after a literal reply transfers the local name."""
        n = self.records.offsets[7] + 1
        data = (self.root / "dev" / "written" / "drafts").read_bytes()
        packet = next(p for p in DRAFT.iter_unpack(data) if p[0] == n)
        self.assertEqual(packet[-3:], (3, 2, 2))
        self.assertEqual(
            self.names.show(draft_text(packet, 3)[6:]), "valley near pine ridge ."
        )
        for i in (1, 13, 14, 15):
            self.assertEqual(
                self.names.show(draft_text(packet, i)[6:]), "valley near central park ."
            )

    def synthetic_book(self) -> None:
        """Construct artificial external literal ballots with different row order."""
        ledger = self.records
        text = array("I", [0, 0])
        starts = array("I")
        data = bytearray()
        form = Struct("<8I")
        rows = range(len(ledger.offsets) - 2, -1, -1)
        for row in rows:
            starts.append(len(text))
            text.extend(ledger.current.row(row))
            text.append(0)
            for n in range(ledger.offsets[row], ledger.offsets[row + 1]):
                r = ledger.record(n)
                data.extend(form.pack(r.w, r.n, 1, r.current, 0, r.current_col, 0, 0))
        starts.append(len(text))
        path = self.root / "prose"
        for area in (
            path / "dev",
            path / "literal",
            path / "overlap",
            self.root / "links/index",
        ):
            area.mkdir(parents=True, exist_ok=True)
        (path / "dev/text").write_bytes(text.tobytes())
        (path / "dev/starts").write_bytes(starts.tobytes())
        (self.root / "links/index/text").write_bytes(
            (self.root / "train/current/text").read_bytes()
        )
        (path / "dev/letters").write_bytes(bytes(len(self.names.words)))
        (path / "literal/dev.one").write_bytes(data)
        (path / "literal/dev.three").write_bytes(data)
        (path / "overlap/dev.six").write_bytes(bytes(ledger.offsets[-1] * 4))
        (path / "overlap/dev.rows").write_bytes(bytes(len(rows) * 8))
        target = self.root / "dev/written"
        (target / "external_rows").write_bytes(array("I", rows).tobytes())
        (target / "alphabetic").write_bytes(bytes(len(self.names.words)))
        (target / "widths").write_bytes(bytes(ledger.offsets[-1] * 16))
        (target / "letter_checks").write_bytes(b"")

    def test_external(self) -> None:
        """A reordered external ledger recovers the local-only control counts."""
        self.synthetic_book()
        score = subprocess.check_output(
            [compile_cpp(self.root, "external"), self.root / "dev", self.root],
            text=True,
        )
        rows = csv.DictReader(StringIO(score), delimiter="\t")
        local = {row["rule"]: row for row in rows if row["group"] == "all"}
        ledger = self.records
        for key, method in (
            ("one", "literal"),
            ("three_col", "columns"),
            ("base_full", "base"),
            ("adopted", "marked"),
        ):
            first = six = 0
            for n in range(ledger.offsets[-1]):
                page, cut = ledger.locate(n)
                truth = pad(ledger.current.row(page)[cut:])
                chosen = ledger.answer(n, method)
                first += truth[0] == chosen[0]
                six += bool(truth[-1]) and truth == chosen
            self.assertEqual(int(local[key]["first"]), first)
            self.assertEqual(int(local[key]["six"]), six)

    def test_mask(self) -> None:
        """Retain a position despite a new spelling on either or both sides."""
        data = (self.root / "dev" / "written" / "masked").read_bytes()
        choices = {r[0]: r for r in OUTCOME.iter_unpack(data)}
        for k in range(1, 4):
            n = self.records.offsets[7 + k] + 4
            entry = choices[n]
            self.assertEqual(entry[1], k)
            self.assertEqual(self.records.record(n).n1, 0)
            self.assertEqual(entry[5], 3)
            desired = pad(self.records.current.row(7 + k)[5:])
            for method in ("masked", "guarded3", "both_masked"):
                self.assertEqual(replies(entry)[method], desired)
        right = self.records.offsets[9] + 4
        self.assertNotEqual(
            self.records.answer(right, "base"), replies(choices[right])["masked"]
        )
