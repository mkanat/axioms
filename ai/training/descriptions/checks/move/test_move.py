# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Check controlled edits, accidental prompt matches and page pairing."""

from __future__ import annotations

import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.descriptions.checks.ledger import Answer, Page
from ai.training.descriptions.checks.move.compare import measures, observe
from ai.training.descriptions.checks.move.competition import (
    MODES,
    UNCHANGED,
    Edit,
    group,
)
from ai.training.descriptions.checks.move.probes import (
    CONDITIONS,
    Question,
    candidates,
    delivery,
    fresh,
    materialize,
)
from ai.training.descriptions.checks.move.score import (
    Reference,
    common_originals,
    count,
    measure,
    paired,
    questions,
    unpack,
)
from ai.training.descriptions.checks.requests import verify

if TYPE_CHECKING:
    from ai.training.descriptions.checks.move.score import Results

ROW = Page(
    0,
    ("letters", "marlitha", "at", "tarlwood", "today", "."),
    ("a", "marlitha", "place"),
    "present",
    "clear",
)
Q = Question(0, 1, 3, 1, "bruxbyol", "brux", "byol", 5, 10)


def writer(*, old: bool) -> Results:
    """Simulate a writer that is either fixed or follows the selected position."""
    out = {}
    for key in CONDITIONS:
        if old or key.startswith("other"):
            words = ROW.label
        else:
            words = ("a", *Q.replacement(key, ROW.paragraph), "place")
        out[key] = Answer("end", words)
    return out


class TestEdits(unittest.TestCase):
    """Use a unique anchor, a control and a following word that must move."""

    def test_positions(self) -> None:
        """One alteration preserves counts and another preserves letters."""
        p = ROW.paragraph
        self.assertEqual(list(candidates(ROW)), [(1, 3)])
        for row in (
            ROW._replace(label=("marlitha",)),
            ROW._replace(label=("marlitha", "tarlwood")),
            ROW._replace(label=("marlitha", "marlitha")),
            ROW._replace(paragraph=(*p, "tarlwood")),
            ROW._replace(paragraph=("marlitha", "tarlwood")),
        ):
            self.assertEqual(list(candidates(row)), [])
        self.assertEqual(Q.prompt("original", p), p)
        self.assertEqual(Q.prompt("one", p)[1], Q.joined)
        self.assertEqual(Q.prompt("two", p)[1:3], (Q.left, Q.right))
        self.assertEqual(Q.prompt("other_one", p)[3], Q.joined)
        self.assertEqual(Q.prompt("other_two", p)[3:5], (Q.left, Q.right))
        self.assertEqual(Counter(Q.prompt("swap", p)), Counter(p))
        self.assertEqual(Q.prompt("swap", Q.prompt("swap", p)), p)
        for a, b in (("one", "two"), ("other_one", "other_two")):
            self.assertEqual("".join(Q.prompt(a, p)), "".join(Q.prompt(b, p)))
        with self.assertRaises(ValueError):
            Q.prompt("unknown", p)

    def test_letters(self) -> None:
        """Check both halves independently and retry when either is known."""
        q, a, b = fresh(ROW, 9, lambda _: False)
        self.assertEqual((len(q), len(a), len(b)), (9, 4, 5))
        self.assertEqual(q, a + b)
        self.assertNotEqual(a, b)
        for old in q, a, b:
            self.assertNotIn(old, fresh(ROW, 9, lambda s, x=old: s == x))

    def test_expected_answers(self) -> None:
        """Off-position insertions must leave the target intact."""
        ref = Reference(ROW.label, 1)
        for key, answer in writer(old=False).items():
            outcome = measure(Q, ROW.paragraph, ref, key, answer)
            self.assertEqual(outcome.placed, not key.startswith("other"))
            self.assertTrue(outcome.exact)
            cap = measure(Q, ROW.paragraph, ref, key, answer._replace(state="limit"))
            self.assertFalse(cap.exact)
            self.assertEqual(cap.placed, outcome.placed)
        wrong = Answer("end", ("else", "here", Q.joined))
        miss = measure(Q, ROW.paragraph, ref, "one", wrong)
        self.assertTrue(miss.anywhere)
        self.assertFalse(miss.placed)
        self.assertFalse(miss.exact)

    def test_pairing(self) -> None:
        """Compare the same successes and guard against improvements by filtering."""
        a = [writer(old=True)]
        b = [writer(old=False)]
        ready = common_originals([Q], [ROW], [a, b])
        self.assertEqual(ready, {0})
        old, x = count([Q], [ROW], a, ready)
        new, y = count([Q], [ROW], b, ready)
        for name in (
            "author",
            "common_original",
            "correct_before",
            "own",
            "matched_frequency",
            "shift_followers",
            "earlier_x",
        ):
            self.assertEqual(old[(name, "joint")]["controls_exact"], 1)
            self.assertEqual(old[(name, "joint")]["all_exact"], 0)
            self.assertEqual(new[(name, "joint")]["all_exact"], 1)
            self.assertEqual(new[(name, "joint")]["selective_position"], 1)
        rows = {
            (r["group"], r["event"]): (r["gain"], r["loss"])
            for r in paired([Q], ready, x, y)
        }
        self.assertEqual(rows[("author", "all_exact")], (1, 0))
        self.assertEqual(rows[("common_original", "swap_kept")], (0, 1))
        b[0]["original"] = Answer("pass", ())
        self.assertEqual(common_originals([Q], [ROW], [a, b]), set())

    def test_delivery(self) -> None:
        """A shuffled replay keeps all edits separate and rejects altered input."""
        out = Path(self.enterContext(TemporaryDirectory()))
        materialize(out, "dev", [ROW], [Q])
        self.assertEqual(questions(out / "dev.questions.tsv"), [Q])
        verify(out / "dev.inputs.sha256")
        results = writer(old=False)
        dest = out / "answer"
        with dest.open("w", encoding="utf-8") as f:
            for i, (name, _) in enumerate(delivery([Q])):
                print(i, 0, "end", " ".join(results[name].words), sep="\t", file=f)
        self.assertEqual(unpack(dest, [Q]), [results])
        (out / "dev.inputs.tsv").write_text("", encoding="utf-8")
        with self.assertRaises(ValueError):
            verify(out / "dev.inputs.sha256")

    def test_competition(self) -> None:
        """The nearby competitor can change while other positions stay fixed."""
        p = ROW.paragraph
        case = Edit(Q, "gardenia", "employed")
        for key, old in UNCHANGED.items():
            self.assertEqual(case.prompt(p, key), Q.prompt(old, p))
        for mode in ("xq", "xw", "xz"):
            self.assertEqual(
                Counter(case.prompt(p, mode)), Counter(case.prompt(p, mode[::-1]))
            )
        proposals = {}
        for key in MODES:
            a, b = case.occupants(p, key)
            changed = case.prompt(p, key)
            self.assertEqual((changed[Q.x], changed[Q.z]), (a, b))
            chosen = p[Q.x] if key.endswith("x") else a
            response = Answer("end", ("a", chosen, "place"))
            event = observe(case, ROW, key, response)
            self.assertEqual(event.exact, not key.endswith("x"))
            self.assertEqual(event.other_at, key.endswith("x"))
            proposals[key] = event
        totals = {(a, b): v for a, b, v in measures(proposals)}
        self.assertEqual(totals[("qr-qx", "exact")]["only_a"], 1)
        self.assertNotIn(("xr-xq", "exact"), totals)
        self.assertEqual(totals[("xw-wx", "old_exact")]["both"], 1)

    def test_bands(self) -> None:
        """Require equal width and both frequency bands for familiar substitutions."""
        self.assertEqual(group("marlitha", 4, 10), group("employed", 7, 99))
        for word, occurrences, n in (
            ("short", 4, 10),
            ("marlitha", 8, 10),
            ("employed", 4, 100),
        ):
            self.assertNotEqual(group("marlitha", 4, 10), group(word, occurrences, n))
        for word, occurrences in (("marlitha", 0), ("mar1itha", 4), ("mårlitha", 4)):
            with self.assertRaises(ValueError):
                group(word, occurrences, 10)
