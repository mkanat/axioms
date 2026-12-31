# ruff: file-ignore[pytest-unittest-assertion]
"""Exercise the scorer on tiny synthetic paragraphs, with all ledger answers fixed."""

from __future__ import annotations

import subprocess
import unittest
from array import array
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.combined.chains.adaptive import Action, choose
from ai.training.prose.combined.chains.audit import period
from ai.training.prose.combined.chains.run import kind, records
from ai.training.prose.history.live import complete
from ai.training.prose.run import compile_program

if TYPE_CHECKING:
    from collections.abc import Iterable

MISSING = 2**32 - 1
END = (0,) * 6
NO_REPLY = (MISSING,) * 6
FIRST = tuple(range(2, 8))
SECOND = tuple(range(8, 14))
ROWS = (
    (1, *FIRST, *SECOND),
    (20, *FIRST, *SECOND),
    (7, 2, 3),
    (4, 5),
    (8, 2, 3, 4, 5),
    (5,) * 131,
    (7,) * 15,
    (6, 99, 6, 99, 6),
    (99, 6, 99),
)
PAGES = (0, 0, 1, 1, 1, 2, 3, 4, 4)
CUTS = tuple(sum(map(len, ROWS[:i])) for i in range(len(ROWS)))


def save(path: Path, values: Iterable[int]) -> None:
    """Write the unsigned integer exchange format."""
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_bytes(array("I", values).tobytes())


def paragraphs(root: Path) -> None:
    """Use the repeated 5 as one long training passage. All other known words occur alone."""
    given = root / "prose/dev"
    starts = [2]
    text = [0, 0]
    literal: list[int] = []
    prior: list[int] = []
    sixes: list[int] = []
    for j, row in enumerate(ROWS):
        first = int(j == 0 or PAGES[j] != PAGES[j - 1])
        text.extend((*row, 0))
        starts.append(len(text))
        for i, w in enumerate(row):
            width = i + 1 if j == 5 else int(w < 32)
            literal.extend((width, 0, 0, 0, 0, 0, 0, 0))
            remains = len(row) - i - 1
            after = tuple(row[i + 1 : i + 7]) if j == 5 else ()
            base = after + (0,) * (6 - len(after)) if width else NO_REPLY
            before = tuple(row[i - 5 : i + 1]) if i >= 5 else NO_REPLY
            prior.extend((*base, *base, *before, first))
            sixes.append(MISSING if remains < 6 else int(j == 5))
    save(given / "text", text)
    save(given / "starts", starts)
    save(given / "pages", PAGES)
    save(root / "links/index/counts", range(33))
    (given / "letters").write_bytes(b"\0" + b"\1" * 99)
    (root / "classes").write_bytes(b"\3" + b"\0" * 99)
    save(root / "prose/literal/dev.one", literal)
    save(root / "prose/combined/dev.prior", prior)
    save(root / "prose/overlap/dev.six", sixes)
    save(root / "prose/overlap/dev.rows", [0] * 10 + [0, 1] + [0] * 6)


def answers(root: Path) -> None:
    """One commitment at six recovers twelve before missing End. Reopening loses eleven."""
    for task in ("next", "six"):
        (root / f"prose/combined/dev.{task}.decisions").write_bytes(
            bytes([1]) * sum(map(len, ROWS))
        )
        save(root / f"prose/literal/dev.short_{task}", [0, *NO_REPLY])
        save(root / f"more.{task}", [])
    save(
        root / "prose/combined/dev.six",
        [
            0,
            *FIRST,
            1,
            1,
            *END[:5],
            6,
            *SECOND,
            12,
            1,
            *END[:5],
            CUTS[1],
            2,
            3,
            1,
            0,
            0,
            0,
            CUTS[1] + 2,
            4,
            5,
            6,
            7,
            8,
            9,
            CUTS[1] + 8,
            10,
            11,
            12,
            13,
            0,
            0,
        ],
    )
    save(root / "prose/combined/dev.next", [0, *FIRST, 6, *SECOND])
    save(
        root.parent / "history/pilot/dev.sixchange",
        [0, 2, 0, 0, 0, 0, 0, CUTS[6] + 5, *((7,) * 6)],
    )
    save(root.parent / "history/pilot/dev.change", [])


class TestChains(unittest.TestCase):
    """Check reference accounting, stride timing, eligibility and stopping."""

    def test_classes(self) -> None:
        """An embedded punctuation mark keeps an otherwise alphabetic spelling mixed."""
        self.assertEqual(
            list(map(kind, ("île", "—", "٣", "can't", "£", ""))), [0, 1, 2, 3, 3, 3]
        )

    def test_overlap(self) -> None:
        """Confirm a direct prefix cycle can go beyond every initial visible piece."""
        prefix = (1, 2, 3, 4, 5, 6, 1)
        for stride in (1, 6):
            generated: tuple[int, ...] = ()
            while len(generated) < 24:
                decision = complete(prefix + generated, (), 0, (), whole=False)
                self.assertEqual(decision.source, "prefix")
                generated += decision.reply[:stride]
            self.assertEqual(generated, prefix[-6:] * 4)
            self.assertEqual(period(prefix, generated), 6)
            self.assertEqual(period(prefix, generated[:6]), 0)

    def test_guard(self) -> None:
        """Show why rejecting a repeated six can create a nonperiodic passage."""
        prefix = (1,)
        earlier = ((1, *FIRST, *FIRST),)
        for whole in (False, True):
            a = complete(prefix, earlier, 0, (), whole=whole)
            self.assertEqual(a.reply, FIRST)
            b = complete(prefix + a.reply, earlier, 1, SECOND, whole=whole)
            self.assertEqual(b.reply, FIRST)
            guarded = SECOND if b.reply == a.reply else b.reply
            self.assertEqual(period(prefix, a.reply + guarded), 0)
            stopped = complete(
                prefix + a.reply + guarded, earlier, 7, (0,), whole=whole
            )
            self.assertEqual(stopped.reply, END)
            self.assertEqual(stopped.source, "training")

    def test_one_position_lost(self) -> None:
        """A whole proposal can give up exactly one supplied position."""
        prefix, earlier = (1, 2), ((2, 3, 5),)
        first = complete(prefix, earlier, 2, (3, 4), whole=True)
        self.assertEqual(first.source, "training")
        advanced = prefix + first.reply[:1]
        whole = complete(advanced, earlier, 3, (4,), whole=True)
        column = complete(advanced, earlier, 3, (4,))
        self.assertEqual((whole.source, whole.width, whole.reply[0]), ("earlier", 2, 5))
        self.assertEqual(
            (column.source, column.width, column.reply[0]), ("training", 3, 4)
        )
        final = complete((*advanced, 5), earlier, 0, (), whole=True)
        self.assertEqual(final.width, 3)
        self.assertEqual(first.width + 2 - final.width, 1)

    def test_commitment(self) -> None:
        """Treat abstention separately and reconsider both kinds of End disagreement."""
        self.assertEqual(choose("first_column", FIRST, (), (), first=True), Action(()))
        self.assertEqual(
            choose("first_whole", FIRST, (), (), first=True), Action(FIRST[:1])
        )
        self.assertEqual(
            choose("shared_column", FIRST, (2, 3, 4, 0), (), first=True),
            Action((2, 3, 4)),
        )
        self.assertEqual(
            choose("end", FIRST, (), (0,), first=False), Action(FIRST[:1], FIRST[1:])
        )
        self.assertEqual(choose("end", (0,), (), FIRST, first=False), Action((0,)))
        self.assertEqual(
            choose("end", (), (), FIRST, first=False), Action(FIRST[:1], FIRST[1:])
        )

    def check_values(self, root: Path) -> None:
        """Check both sides of End, explicit abstention, unlimited runs and article boundaries."""
        rows = list(records(root / "sample.tsv"))
        self.assertEqual(len(rows), sum(map(len, ROWS)))
        top = rows[0]
        self.assertEqual(top["combined_whole_1"], "1.0")
        self.assertEqual(top["combined_whole_6"], "12.2")
        self.assertEqual(top["combined_column_6"], "12.4")
        self.assertEqual(top["history_whole_6"], "1.1")
        self.assertEqual(top["strong_whole_6"], "0.3")
        self.assertEqual(top["corroborate_whole_6"], "0.1")
        self.assertEqual(rows[CUTS[1]]["earlier"], "12")
        self.assertEqual(rows[CUTS[4]]["earlier"], "2")
        self.assertEqual(rows[CUTS[5]]["one_whole_1"], "130.4")
        self.assertEqual(rows[CUTS[5]]["one_column_6"], "130.4")
        self.assertEqual(rows[CUTS[5]]["training"], "130")
        repeated = rows[CUTS[6] + 5]
        self.assertEqual(repeated["prefix"], "6")
        self.assertEqual(repeated["history_whole_6"], "6.1")
        self.assertEqual(repeated["guarded_whole_6"], "0.1")
        self.assertEqual(rows[CUTS[7]]["training"], "0")
        self.assertEqual(rows[CUTS[8]]["earlier"], "2")
        adaptive = next(records(root / "adaptive_sample.tsv"))
        self.assertEqual(adaptive["combined_first_column"], "12.4")
        self.assertEqual(adaptive["combined_first_whole"], "12.2")
        self.assertEqual(adaptive["combined_once"], "1.0")
        self.assertEqual(adaptive["combined_end"], "2.1")
        # The second opening can only finish correctly if some step consumes
        # an intermediate number of Masses. Here it must be two.
        upper = list(records(root / "reach_sample.tsv"))[CUTS[1]]
        self.assertEqual(upper["combined_one"], "1.0")
        self.assertEqual(upper["combined_six"], "2.0")
        self.assertEqual(upper["combined_mixed"], "2.0")
        self.assertEqual(upper["combined_any"], "12.1")
        width = list(records(root / "width_sample.tsv"))
        self.assertEqual(width[CUTS[6] + 5]["article"], "0")
        self.assertEqual(width[CUTS[6] + 6]["article"], "1")
        self.assertEqual(width[CUTS[6] + 13]["article"], "8")
        self.assertEqual(width[CUTS[1] + 12]["article"], "12")

    def check_reports(self, root: Path) -> None:
        """Test horizons on either side of a full block and an unknown reused spelling."""
        scores = {(r["writer"], r["h"]): r for r in records(root / "runs.tsv")}
        whole = scores[("combined_whole_6", "12")]
        column = scores[("combined_column_6", "12")]
        self.assertEqual(whole["hits"], column["hits"])
        self.assertEqual(int(whole["complete_long"]) + 1, int(column["complete_long"]))
        self.assertEqual(scores[("one_whole_1", "120")]["hits"], "11")
        loss = next(
            r
            for r in records(root / "retain.tsv")
            if r["writer"] == "combined_whole_6" and r["h"] == "12"
        )
        self.assertEqual(loss["inside"], "1")
        self.assertEqual(loss["outside"], "1")
        unseen = next(
            r
            for r in records(root / "absence.tsv")
            if r["h"] == "12" and r["writer"] == "combined_whole_6"
        )
        for label in (
            "hits",
            "distinct",
            "new_block",
            "new_six",
            "new_pair",
            "new_join",
        ):
            self.assertEqual(unseen[label], "1")
        words = {
            r["feature"]: r
            for r in records(root / "words.tsv")
            if r["writer"] == "one_whole_1" and r["h"] == "1"
        }
        self.assertEqual(words["new_spelling"]["available"], "3")
        self.assertEqual(words["supplied_new"]["available"], "2")
        self.assertEqual(words["unavailable"]["available"], "1")
        self.assertEqual(words["unavailable"]["hits"], "0")
        at12 = [
            r
            for r in records(root / "revision.tsv")
            if r["voice"] == "whole" and r["h"] == "12"
        ]
        self.assertEqual(
            [(r["place"], r["gains"], r["losses"]) for r in at12], [("2", "0", "1")]
        )

    def test_binary(self) -> None:
        """Build fixtures from scratch and reject a duplicate sparse answer."""
        with TemporaryDirectory() as d:
            root = Path(d) / "pilot"
            paragraphs(root)
            answers(root)
            program = compile_program("combined/chains/score", root)
            command = [
                program,
                root,
                "dev",
                "pilot",
                root,
                root / "more",
                root / "classes",
            ]
            subprocess.run(command, capture_output=True, check=True)
            self.check_values(root)
            self.check_reports(root)
            save(root / "more.six", [0, *END, 0, *END])
            failed = subprocess.run(command, capture_output=True, check=False)
            self.assertNotEqual(failed.returncode, 0)
            self.assertIn(b"excess", failed.stderr)
