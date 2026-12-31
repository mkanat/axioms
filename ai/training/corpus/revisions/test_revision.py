"""Check matching, abstention and provenance on small articles with known positions."""

# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion, suspicious-non-cryptographic-random-usage]  # stdlib

from __future__ import annotations

import contextlib
import io
import random
import shutil
import tempfile
import unittest
from array import array
from itertools import combinations, pairwise
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.corpus.revisions import audit, controls, dates, prepare, review, verify
from ai.training.corpus.revisions.pairs import pairs

if TYPE_CHECKING:
    from ai.training.corpus.revisions.controls import Article, Starts

A = "My blue cat circled behind a yellow flower pot ."
B = "A bright blue house stood on the other hill ."
C = "We saw the sun as it rose above the mountain ."


def article(*lines: str) -> Article:
    """Treat each supplied tokenized line as a paragraph."""
    return [tuple(x.split()) for x in lines]


def brute(points: Starts) -> tuple[int, int]:
    """Test every subset and both overlap rules directly."""
    ordered = freely = 0
    for length in range(1, len(points) + 1):
        for subset in combinations(points, length):
            a = [p for p, _ in subset]
            b = [q for _, q in subset]
            if any(
                v - u < 3 for axis in (sorted(a), sorted(b)) for u, v in pairwise(axis)
            ):
                continue
            freely = max(freely, length)
            if b == sorted(b):
                ordered = max(ordered, length)
    return ordered, freely


class ControlTests(unittest.TestCase):
    """Challenge overlap, direction and threshold choices independently."""

    def test_exhaustive(self) -> None:
        """Compare packed counts, with and without order, to all subsets."""
        rng = random.Random(337)
        for size in range(1, 10):
            for _ in range(32):
                xs, ys = (rng.sample(range(15), size) for _ in range(2))
                points = tuple(sorted(zip(xs, ys, strict=True)))
                expected, free = brute(points)
                self.assertEqual(controls.ordered(points), expected)
                self.assertEqual(controls.unordered(points, expected), free)
                self.assertEqual(controls.search(points), free)

    def test_reuse(self) -> None:
        """Reject every occurrence of the same triple, even within a paragraph."""
        self.assertFalse(
            list(controls.common(article(A, A), article(A), 3, masked=None))
        )
        self.assertFalse(
            list(controls.common(article(A), article(A, A), 3, masked=None))
        )
        self.assertFalse(
            list(controls.common(article(A + " " + A), article(A), 3, masked=None))
        )

    def test_both_margins(self) -> None:
        """Reject a close competitor even where it fails a separate cutoff."""
        rows = article(A, B, C)
        table = controls.Support(
            rows, rows, {0: {0: 3, 1: 2}, 1: {0: 2, 1: 3}, 2: {0: 3}}
        )
        self.assertEqual(table.assess(0), "margin")
        self.assertEqual(table.assess(2), "reciprocal")
        self.assertEqual(controls.choose({4: 7, 2: 7}), controls.Pick(2, 7, 7))

    def test_coverage(self) -> None:
        """Apply cutoffs to both widths and admit exactly three fifths."""
        x = article(A, A + " a b c d e f", A + " a b c d e")
        table = controls.Support(x, x, {0: {1: 3}, 1: {0: 3}, 2: {2: 3}})
        self.assertEqual(
            [table.assess(i) for i in range(3)], ["sparse", "sparse", "retained"]
        )

    def test_order(self) -> None:
        """Allow cross-paragraph reversals but preserve order within a match."""
        left = article(A, B, C)
        right = article(C, B, A)
        table = controls.collections(left, right, hide=False)["ordered"]
        self.assertEqual(
            [(p.old, p.new) for p in table.records(0, 0)], [(0, 2), (1, 1), (2, 0)]
        )
        x = article("a b c d e f g h i")
        y = article("g h i d e f a b c")
        self.assertEqual(
            controls.collections(x, y, hide=False)["ordered"].pick(0).count, 1
        )

    def test_mask(self) -> None:
        """Exclude triples that touch even one hidden spelling on either side."""
        text = article(A, B, C)
        all_keys = set(controls.common(text, text, 3, masked=None))
        hidden = set(controls.common(text, text, 3, masked=True))
        visible = set(controls.common(text, text, 3, masked=False))
        self.assertEqual(all_keys, hidden | visible)
        self.assertFalse(hidden & visible)
        self.assertTrue(visible)
        self.assertTrue(hidden)
        for word in text[0]:
            self.assertEqual(
                controls.withheld(word), controls.withheld(word.swapcase())
            )

    def test_unanswered(self) -> None:
        """Abstain explicitly where no visible triples remain."""
        methods = controls.collections(article("a"), article("b"), hide=True)
        result = audit.predictions(0, methods)
        self.assertEqual(result["ordered_retained"], -1)
        self.assertEqual(result["neighbor"], -1)

    def test_interfering_marker(self) -> None:
        """An unseen word may move into a different paragraph from its neighbors."""
        candidates = [
            chr(ord("a") + i) + chr(ord("a") + j) for i in range(26) for j in range(26)
        ]
        hidden = [w for w in candidates if controls.withheld(w)]
        self.assertGreaterEqual(len(hidden), 2)
        a, b = hidden[:2]
        q = audit.markers(article(f"{a} {b}"), article(a, b))
        self.assertEqual((q[0].shared, q[0].targets), (2, 2))


class AttributionTests(unittest.TestCase):
    """Check labels available only after publication."""

    def test_date_join(self) -> None:
        """Require both source coordinates and both identifiers."""
        source = dates.Address(0, 1, 12, 42)
        dest = io.StringIO()
        dates.join([(source, "2025-01-02")], [(source, "dev")], {"dev": dest})
        self.assertEqual(dest.getvalue(), "12\t42\t2025-01-02\n")
        for replaced in (
            source._replace(row=0),
            source._replace(page=11),
            source._replace(revision=41),
        ):
            with self.assertRaises(ValueError):
                dates.join([(source, "2025-01-02")], [(replaced, "dev")], {"dev": dest})

    def test_period(self) -> None:
        """Keep the uncertain months separate."""
        self.assertEqual(
            [
                verify.period(t)
                for t in ("2023-09-30", "2023-10-01", "2023-12-31", "2024-01-01")
            ],
            [1, 2, 2, 3],
        )

    def test_packet(self) -> None:
        """Sample at most once per page and preserve the count across shuffles."""
        items = [
            (label, review.Subject(page, r, r + 1))
            for label in ("a", "b")
            for page in range(8)
            for r in range(4)
        ]
        targets = {"a": 2, "b": 3}
        panel = review.choose(items, targets)
        self.assertEqual(panel, review.choose(reversed(items), targets))
        self.assertEqual(len({subject.page for _, subject in panel}), 5)

    def test_later_text(self) -> None:
        """Detect a page, revision or case change in an assigned paragraph."""
        prefix = b"7\t31\t"
        digest = verify.seal(prefix, b"Water\n")
        row = verify.Record(7, 12, 0, b"land", b"Water", digest)
        page = verify.Page(7, 12, 0, [b"land"])
        page.verify(row, bytearray(digest))
        with self.assertRaises(ValueError):
            page.verify(row, bytearray(verify.seal(prefix, b"water\n")))
        with self.assertRaises(ValueError):
            page.verify(row._replace(page=8), bytearray(digest))
        with self.assertRaises(ValueError):
            page.verify(row, bytearray(verify.seal(b"7\t32\t", b"Water\n")))


def fixtures(root: Path, pages: list[tuple[int, list[str], list[str] | None]]) -> None:
    """Keep old page order but reverse the newer export, with additional pages."""
    old = root / "articles"
    compact = root / "encyclopedia"
    new = root / "links"
    look = old / "locations" / "dev"
    for folder in (look, new, compact):
        folder.mkdir(parents=True)
    ids = array("I")
    rows = array("I", [0])
    offsets = array("Q", [0])
    leads = []
    with (old / "dev.txt").open("wb") as text:
        for page, article_rows, _ in pages:
            ids.append(page)
            leads.append(article_rows[0])
            rows.append(rows[-1] + len(article_rows))
            text.write(("\n".join(article_rows) + "\n").encode())
            offsets.append(text.tell())
    for name, values in (("ids", ids), ("rows", rows), ("text", offsets)):
        (look / name).write_bytes(values.tobytes())
    (compact / "dev.ids").write_text("\n".join(map(str, ids)) + "\n", encoding="ascii")
    (compact / "dev.txt").write_text("\n".join(leads) + "\n", encoding="utf-8")
    with (
        (new / "dev.pages").open("w", encoding="ascii") as meta,
        (new / "dev.txt").open("w", encoding="utf-8") as lines,
    ):
        start = 0
        for i, (page, _, new_rows) in enumerate([*reversed(pages), (9900, [C], [B])]):
            if new_rows is None:
                continue
            end = start + len(new_rows)
            print(
                page, 3000 + page, 0, i, start, end, "Title", "url", sep="\t", file=meta
            )
            for line in new_rows:
                print(line, file=lines)
            start = end


@unittest.skipUnless(shutil.which("g++"), "C++20 required")
class ReorderingTests(unittest.TestCase):
    """Compare the full C++ archive join with Python's independent count."""

    def test_join(self) -> None:
        """Challenge many random disjointness decisions and the two lead exports."""
        source: list[tuple[int, list[str], list[str] | None]] = [
            (10, [A, B, C], [C, B, A]),
            (11, [A], None),
            (12, [B], []),
            (14, [A, A], [A]),
            (9, [C, "", A], [A, B, C]),
        ]
        rng = random.Random(5083)
        for page in range(50, 100):
            words = rng.choices(list("abcd1234"), k=60)
            modified = words.copy()
            for _ in range(6):
                modified[rng.randrange(len(words))] = "β"
            old = [" ".join(words), A, B]
            new = [C, " ".join(modified), A]
            source.append((page, old, new))
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            fixtures(root, source)
            program = root / "prepare"
            prepare.build(program)
            output = root / "revisions"
            with contextlib.redirect_stdout(io.StringIO()):
                prepare.run(program, "dev", root, block=4096, early=True)
            expected = {
                name: prepare.digest(output / f"dev.{name}.tsv")
                for name in prepare.EXPORTS
            }
            leads = list(pairs("dev", "leads", output))
            self.assertEqual((leads[0].old, leads[0].new), (A, C))
            self.assertEqual(len(leads), len(source) - 2)
            self.assertEqual(
                len(list(pairs("dev", "pairs", output))),
                int(
                    dict(
                        line.split()
                        for line in (output / "dev.counts.tsv")
                        .read_text(encoding="ascii")
                        .splitlines()
                    )["pairs"]
                ),
            )
            self.assertEqual(
                (output / "dev.missing.tsv").read_text(encoding="ascii"),
                "9900\tonly_2026\n11\tonly_2023\n12\tempty_2026\n",
            )
            self.check_evidence(output, source)
            with contextlib.redirect_stdout(io.StringIO()):
                prepare.run(program, "dev", root)
            for name, value in expected.items():
                self.assertEqual(prepare.digest(output / f"dev.{name}.tsv"), value)

    def check_evidence(
        self, output: Path, source: list[tuple[int, list[str], list[str] | None]]
    ) -> None:
        """Recompute all row choices and margins from the original token arrays."""
        expected = []
        old = 0
        new = sum(len(y or []) for _, _, y in source)
        for _, x, y in source:
            if y:
                new -= len(y)
                supports = controls.collections(article(*x), article(*y), hide=False)
                expected.extend(supports["ordered"].records(old, new))
            old += len(x)
        actual = [
            controls.Record(*map(int, row.split()))
            for row in (output / "dev.evidence.tsv")
            .read_text(encoding="ascii")
            .splitlines()
        ]
        self.assertEqual(expected, actual)
