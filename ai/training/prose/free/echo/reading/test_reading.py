"""Test the draw, disclosure boundaries and both scores on synthetic examples."""

from __future__ import annotations

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
import csv
import unittest
from array import array
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.combined.run import stamp
from ai.training.prose.free.echo.reading.changes import Change, Step, rejected
from ai.training.prose.free.echo.reading.design import (
    CHANGES,
    ORIGINAL,
    SAMPLES,
    Pair,
    first_pair,
    ledgers,
    select,
    shift,
)
from ai.training.prose.free.echo.reading.evidence import census
from ai.training.prose.free.echo.reading.measure import report
from ai.training.prose.free.echo.reading.packets import (
    MARKED,
    PROBES,
    WHOLE,
    extend,
    marked,
    prepare,
)
from ai.training.prose.free.echo.reading.ratings import (
    archive,
    checked,
    create,
    recover,
)
from ai.training.prose.free.metrics import repeated
from ai.training.prose.free.reading.checks import Display
from ai.training.prose.free.reading.design import Form, Panel, Trial
from ai.training.prose.free.reading.material import (
    FIRST,
    LAST,
    OMITTED,
    WIDTH,
    Answer,
    Corpus,
)
from ai.training.prose.free.sample import GROUPS, Opening

if TYPE_CHECKING:
    from ai.training.prose.free.echo.reading.packets import Study

SIX = (2, 3, 4, 5, 6, 7)
TWICE = Answer(SIX + SIX, "End")
OTHER = Answer((*SIX, 8), "End")


class Boundaries(unittest.TestCase):
    """Protect both locations from accidental shifts or hidden markers."""

    def test_earliest(self) -> None:
        """Include adjacent, disjoint and overlapping repeats, excluding End."""
        for n in range(6, 12):
            for words in product((1, 2), repeat=n):
                pair = first_pair(words)
                self.assertEqual(pair is not None, repeated(words))
                if pair:
                    self.assertTrue(pair.kept(words, words))
                    self.assertFalse(repeated(words[: pair.second + 5]))
        self.assertEqual(first_pair((*SIX, 9, *SIX)), Pair(0, 7))
        self.assertEqual(first_pair((1,) * 13), Pair(0, 1))
        self.assertFalse(Pair(0, 6).kept(TWICE.words, OTHER.words))

    def test_overlap(self) -> None:
        """A position can belong to both marked intervals."""
        view = Display("one", "a b a b a b a b c", "open")
        tagged = marked(view, Pair(0, 2))
        self.assertEqual(tagged.candidate, "[A] a b [B] a b a b [/A] a b [/B] c")
        with self.assertRaisesRegex(ValueError, "do not repeat"):
            marked(view, Pair(0, 3))

    def test_decision(self) -> None:
        """Skip earlier supported pairs and require the refused pair to disappear."""
        flags = "0,0,0,0,0,0"
        yes = "1,1,1,0,1,1"
        first = f"7,7,{yes},{flags}"
        second = f"8,7,{flags},{flags}"
        before = Answer((*SIX, 9, *SIX, 9), "End")
        after = Answer((*SIX, 9, *SIX, 8), "End")
        self.assertEqual(rejected(f"{first} {second}", before, after, 12), Pair(1, 8))
        with self.assertRaisesRegex(ValueError, "no rejected"):
            rejected(first, before, after, 12)
        with self.assertRaisesRegex(ValueError, "still in"):
            rejected(second, before, before, 12)

    def test_shift(self) -> None:
        """Keep the entire first changed block, including an earlier End."""
        self.assertEqual(shift(TWICE, OTHER), 6)
        self.assertEqual(shift(TWICE, Answer(SIX, "End")), 6)
        self.assertEqual(shift(TWICE, Answer(SIX + SIX, "abstain")), 12)
        self.assertEqual(shift(TWICE, Answer(TWICE.words[:-1], "End")), 6)
        for bad in (TWICE, Answer((), "End")):
            with self.assertRaisesRegex(ValueError, "sharing"):
                shift(TWICE, bad)

    def test_clip(self) -> None:
        """Only the opening is clipped, once, even if it already had an omission."""
        given = tuple(range(1, WIDTH + 1))
        longer = extend(given, SIX)
        self.assertEqual(longer, (*given[:FIRST], OMITTED, *given[-LAST + 6 :], *SIX))
        self.assertEqual(extend(longer, SIX), extend(given, TWICE.words))


class Draw(unittest.TestCase):
    """Check the original census and the article-disjoint extra controls."""

    def test_selection(self) -> None:
        """Add every remaining repeating author without altering the other draw."""
        corpus = Corpus.__new__(Corpus)
        corpus.words = memoryview(array("I", [0, 0] + [1, *TWICE.words, 0] * 4))
        corpus.starts = memoryview(array("I", [2, 16, 30, 44, 58]))
        corpus.pages = memoryview(array("I", range(4)))
        corpus.overlap = memoryview(array("I", [0] * 8))
        entries = []
        for i in range(4):
            answers = {ORIGINAL: TWICE if not i else OTHER, "observed": TWICE}
            entries.append((Opening(13 * i, i, i, 1), answers))
        one = select("random", iter(entries), corpus, target=1)
        two = select("random", reversed(entries), corpus, target=1)
        self.assertEqual(one[1], two[1])
        self.assertEqual([p.eligible for p in one], [1, 3, 2])
        self.assertEqual([len(p.cases) for p in one], [1, 1, 2])
        self.assertEqual(sorted(t.q.page for p in one for t in p.cases), list(range(4)))

    def test_ledger(self) -> None:
        """A nonrepeating original can change under observed alone."""
        with TemporaryDirectory() as directory:
            base = Path(directory)
            old, new = base / "old", base / "new"
            for folder in (old, new):
                folder.mkdir()
                (folder / "openings.tsv").write_text("1\t1\t1\t1\n", encoding="ascii")
                for name in (ORIGINAL, *CHANGES):
                    (folder / f"{name}.tsv").write_text(
                        "1\tEnd\t2 3 4 5 6 7 8\n", encoding="ascii"
                    )
                stamp(list(folder.glob("*.tsv")), folder / "issued.sha256")
            self.assertEqual(len(list(ledgers(old, new))), 1)
            (new / "observed.tsv").write_text(
                "1\tEnd\t2 3 4 5 6 7 9\n", encoding="ascii"
            )
            with self.assertRaisesRegex(ValueError, "Changed ledger"):
                list(ledgers(old, new))
            stamp(list(new.glob("*.tsv")), new / "issued.sha256")
            self.assertEqual(len(list(ledgers(old, new))), 1)
            for words, error in (
                ("2 3 4 5 6 7 9", "outside repeat"),
                ("1 3 4 5 6 7 8", "first step"),
            ):
                (new / "signed.tsv").write_text(f"1\tEnd\t{words}\n", encoding="ascii")
                stamp(list(new.glob("*.tsv")), new / "issued.sha256")
                with self.assertRaisesRegex(ValueError, error):
                    list(ledgers(old, new))

    def test_census(self) -> None:
        """Choose the earliest pair independently of ledger order."""
        with TemporaryDirectory() as directory:
            base = Path(directory)
            inputs = []
            for group in GROUPS:
                (base / group).mkdir()
                path = base / group / "issued.sha256"
                path.write_text(group, encoding="ascii")
                inputs.append(path)
            stamp(inputs, base / "inputs.sha256")
            ledger = base / "repeats.tsv"
            ledger.write_text(
                "sample\tn\tmethod\tstart\td\texact\th_exact\n"
                "random\t7\tauthor\t11\t5\t1\t0\n"
                "random\t7\tauthor\t9\t6\t0\t1\n",
                encoding="ascii",
            )
            stamp([ledger], base / "results.sha256")
            self.assertEqual(
                census(base, base), {("random", 7, "author"): (Pair(3, 9), "supplied")}
            )
            ledger.write_text("changed", encoding="ascii")
            with self.assertRaisesRegex(ValueError, "Changed census"):
                census(base, base)


def synthetic(base: Path) -> Study:
    """Build a tiny complete source, one repeated answer and two competing changes."""
    words = b"\nentry\na\nb\nc\nd\ne\nf\ng\nh\n"
    starts = [0, *(i + 1 for i, ch in enumerate(words) if ch == 10)]
    for name in ("links/index", "prose/live", "prose/train", "prose/dev"):
        (base / name).mkdir(parents=True)
    (base / "links/index/words").write_bytes(words)
    (base / "prose/train/letters").write_bytes(bytes(len(starts) - 1))
    (base / "prose/dev/new").write_bytes(b"")
    (base / "prose/live" / f"{sha256(words).hexdigest()}.names").write_bytes(
        array("I", starts).tobytes()
    )
    (base / "links/dev.pages").write_text("1\ta\tb\tc\t0\t1\td\n", encoding="ascii")
    (base / "links/dev.txt").write_text("entry a b c d e f g\n", encoding="ascii")
    alternatives = {
        ORIGINAL: TWICE,
        "signed": OTHER,
        "never": OTHER,
        "literal": TWICE,
        "observed": Answer((*SIX, 9), "End"),
        "author": OTHER,
    }
    forms = {method: Form((1,), answer) for method, answer in alternatives.items()}
    trial = Trial(Opening(0, 0, 0, 1), forms, clean=True)
    panels = []
    for group in GROUPS:
        for sample in SAMPLES:
            cases = [trial] if (group, sample) == ("random", "repeat") else []
            panels.append(Panel(f"{group}.{sample}", 1, 1, len(cases), cases))
    event = Change(6, Pair(0, 6), Step("prefix", 0, SIX), Step("literal", 12, (8, 0)))
    return prepare(panels, base, "dev", {("random.repeat", 0): event})


def fixture_answers(study: Study, folder: Path) -> None:
    """Give only the synthetic example fixed grades with a known paired count."""
    marks = {p.display: p.mark for p in PROBES}
    for offset in (WHOLE, 6):
        marks[study.views[("random.repeat", 0, ORIGINAL, offset)]] = "22U1"
    marks[study.views[("random.repeat", 0, ORIGINAL, MARKED)]] = "D"
    marks[study.views[("random.repeat", 0, "observed", WHOLE)]] = "20U0"
    for packet in study.packets:
        text = "".join(
            f"{i}\t{marks.get(v, '22U0')}\n" for i, v in enumerate(packet.views, 1)
        )
        (folder / "answers" / f"{packet.name}.tsv").write_text(text, encoding="ascii")


class Protocol(unittest.TestCase):
    """Exercise the complete archive, blinding and paired analysis."""

    def test_bindings(self) -> None:
        """Collapse identical text while keeping both independent assessments."""
        with TemporaryDirectory() as directory:
            base = Path(directory)
            study = synthetic(base)
            seen = Counter(
                v for p in study.packets for v in p.views if v in study.views.values()
            )
            self.assertEqual(len(seen), 6)
            self.assertEqual(set(seen.values()), {2})
            self.assertTrue(
                all(sum(v in seen for v in p.views) == 1 for p in study.packets)
            )
            create(study, base)
            with self.assertRaises(FileNotFoundError):
                archive(study, base)
            fixture_answers(study, base)
            data = archive(study, base)
            result = recover(study, data)
            self.assertEqual(len(result.main.judgments), 5)
            self.assertEqual(len(result.focus.judgments), 1)
            with self.assertRaisesRegex(ValueError, "Changed assignment"):
                recover(study, data.replace(study.digest(), "other"))
            first = study.packets[0]
            with self.assertRaisesRegex(ValueError, "Packet mismatch"):
                recover(study, data.replace(first.digest(), "other"))
            (base / "packets" / f"{first.name}.tsv").write_text(
                "changed", encoding="ascii"
            )
            with self.assertRaisesRegex(ValueError, "Changed packet"):
                archive(study, base)

    def test_scoring(self) -> None:
        """Separate losing the subject from successfully repairing the loop."""
        with TemporaryDirectory() as directory:
            base = Path(directory)
            study = synthetic(base)
            create(study, base)
            fixture_answers(study, base)
            readings = recover(study, archive(study, base))
            index = {("random", 0, ORIGINAL): (Pair(0, 6), "neither")}
            report(study, readings, base, index)
            with (base / "repairs.tsv").open(encoding="ascii") as stream:
                rows = {
                    r["method"]: r
                    for r in csv.DictReader(stream, delimiter="\t")
                    if r["group"] == "random" and r["sample"] == "changed"
                }
            self.assertEqual(rows["signed"]["usable"], "1")
            self.assertEqual(rows["observed"]["cleared"], "1")
            self.assertEqual(rows["observed"]["usable"], "0")
            self.assertEqual(rows["observed"]["lost_connection"], "1")
            self.assertEqual(rows["literal"]["cleared"], "0")
            with self.assertRaisesRegex(ValueError, "Inconsistent first repeat"):
                report(
                    study,
                    readings,
                    base,
                    {("random", 0, ORIGINAL): (Pair(0, 5), "neither")},
                )

    def test_purpose_format(self) -> None:
        """Each family has its own grade alphabet and fixed row order."""
        views = [p.display for p in PROBES[:3]]
        self.assertEqual(checked("1\tP\n2\tD\n3\tU", "f", views), ["P", "D", "U"])
        for bad in ("2\tP", "1\t22S1", "1\t?", "1\tPP"):
            with self.assertRaisesRegex(ValueError, "row 1"):
                checked(bad, "f", views[:1])
