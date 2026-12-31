"""Small tests of the observable boundary and the independent article scans."""

# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]

from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

from ai.training.initials.expand.align import Groups, Origins, local, strongest
from ai.training.initials.expand.context import Example, Page, Prompt
from ai.training.initials.expand.continuation import Direct, Support, best, contexts
from ai.training.initials.expand.longer import Longer, Place, short
from ai.training.initials.expand.observe import Link, Reference, links
from ai.training.initials.expand.review import extract, judged


def page(*lines: str) -> Page:
    """Turn tokenized paragraphs into a page with position references."""
    rows = [s.split() for s in lines]
    refs: dict[str, list[Reference]] = defaultdict(list)
    for i, row in enumerate(rows, 10):
        for link in links(row):
            x = row[link.at]
            phrase = " ".join(row[link.start : link.stop])
            refs[x].append(Reference(1, i, link, x, phrase))
    return Page(1, 10, rows, dict(refs))


def one(line: str) -> Example:
    """Read a synthetic occurrence without subsequent plain mentions."""
    return next(page(line).examples(train=True))


class TestObservations(unittest.TestCase):
    """Verify the definition of a challenge before learning from it."""

    def test_spelling(self) -> None:
        """Require the right letters in order and the closing mark."""
        self.assertEqual(
            list(links(["Arc", "of", "Light", "(", "AL", ")"])), [Link(4, 0, 3)]
        )
        self.assertEqual(
            list(links(["AL", "(", "Arc", "of", "Light", ")"])), [Link(0, 2, 5)]
        )
        self.assertEqual(one("AL ( Arc a b c d Light )").kind, "immediate")
        for invalid in (
            "AL ( Arc )",
            "LA ( Arc Light )",
            "AL ( Arc of Light",
            "AL ( Arc o-f Light )",
            "AL ( Arc / Light )",
            "AL ( Arc a b c d e Light )",
            "Arc of Light ( AL ?",
            "Arc Light ( Al )",
            "Arc Light ( A )",
        ):
            self.assertFalse(list(links(invalid.split())))

    def test_no_label(self) -> None:
        """Changing every hidden word and the article cannot change the prompt."""
        a = one("new Arc Light ( AL ) here")
        b = one("new AL ( Another Lake ) there")
        c = one("new AL now , then An Island ( AI ) , Air Line ( AL )")
        self.assertEqual(
            (a.prompt, b.prompt, c.prompt), (Prompt("AL", ("new",), 1),) * 3
        )
        self.assertEqual((a.kind, b.kind, c.kind), ("contract", "immediate", "later"))
        self.assertEqual((a.answer, b.answer, c.answer), ("here", "(", "now"))
        for ex in (a, b, c, one("AL ( Arc Light )")):
            self.assertEqual(Example.read(ex.serialize()), ex)

    def test_recursive_name(self) -> None:
        """An embedded short spelling is part of its longer form."""
        body = page("Before RPM Package Manager ( RPM ) at RPM .")
        first, later = list(body.examples(train=True))
        self.assertEqual((first.kind, first.cut, first.answer), ("contract", 1, "at"))
        self.assertEqual((later.kind, later.answer), ("repeat", "."))
        body = page("RPM ( RPM Package Manager ) and RPM .")
        first, later = list(body.examples(train=True))
        self.assertEqual((first.kind, later.prompt.local(1)), ("immediate", ("and",)))

    def test_multiple(self) -> None:
        """Keep one conflict marker and omit every conflicting later use."""
        body = page("AL ( Arc Light )", "All Lakes ( AL )", "AL")
        (only,) = list(body.examples(train=True))
        self.assertEqual((only.kind, only.spelling), ("conflict", ""))
        self.assertEqual(Groups([only]).conflicts["AL"], {1})

    def test_exposure(self) -> None:
        """Detect both distant labels and visible spans over a paragraph join."""
        for body in (
            page("Arc Light", "foo " * 120, "AL .", "Arc Light ( AL )"),
            page("Arc", "Light AL .", "Arc Light ( AL )"),
        ):
            first = next(body.examples(train=False))
            self.assertTrue(first.seen)
        self.assertEqual(first.prompt, Prompt("AL", ("arc", "light"), 1))
        self.assertEqual(first.answer, ".")

    def test_panel(self) -> None:
        """Readers never see a supplied answer or a second candidate near the slot."""
        row = [
            "Air",
            "Line",
            "called",
            "AL",
            "odd",
            ".",
            "Arc",
            "Light",
            "(",
            "AL",
            ")",
        ]
        self.assertEqual(
            extract(row, 3, {"arc light", "air line"}), "called [AL] odd ."
        )
        self.assertEqual(judged(["id Y"], {"id"}), {"id": "Y"})
        for rows in (list[str](), ["id M"], ["id U", "id X"]):
            with self.assertRaises(ValueError):
                judged(rows, {"id"})


class TestPositions(unittest.TestCase):
    """Prove the bit operations agree with plain column counts in small cases."""

    def test_parallel(self) -> None:
        """Use every combination of up to three witnesses for three columns."""
        for allowed, *masks in product(range(8), repeat=4):
            scores = {
                j: sum(bool(c & j) for c in masks) for j in (1, 2, 4) if allowed & j
            }
            high = max(scores.values(), default=0)
            winner = sum(j for j, v in scores.items() if v == high)
            self.assertEqual(strongest(allowed, masks), (winner, high))

    def test_alignment(self) -> None:
        """Check competing readings on exactly the same Mass."""
        cases = [
            one(text)._replace(page=i)
            for i, text in enumerate(
                (
                    "on rail Air Line ( AL )",
                    "by rail Air Line ( AL )",
                    "on land All Lakes ( AL )",
                    "by land All Lakes ( AL )",
                )
            )
        ]
        q = Prompt("AL", ("on", "land"), 2)
        self.assertEqual(list(local(q)), [(-1, "land"), (-2, "on"), (-3, "")])
        self.assertEqual(
            list(local(q, reverse=True)), [(-1, "on"), (-2, "land"), (-3, "")]
        )
        self.assertFalse(Groups.active(cases[:3]))
        self.assertTrue(Groups.active(cases))
        value = Origins(cases, [q]).read(q)
        self.assertEqual((value.fit, value.also, value.pages), (2, 3, 4))
        self.assertEqual(value.choices["common"], "air line")
        self.assertEqual(value.choices["align"], "all lakes")

    def test_columns(self) -> None:
        """Require repeated support and keep raw and declared uses distinct."""
        q = Prompt("AL", ("near", "the"), 2)
        self.assertEqual(
            list(contexts(q.before)), [(), ("the",), q.before, ("", *q.before)]
        )
        table = Direct([q])
        table.add(q.before, "x", marked=False)
        table.add(q.before, "y", marked=True)
        table.add(q.before, "y", marked=True)
        self.assertEqual(short(q, table), Place(0, Counter(x=1)))
        self.assertEqual(best(table.votes(q).raw, ""), "y")
        table.add(("from", "the"), "x", marked=False)
        self.assertEqual(short(q, table), Place(1, Counter(x=2)))
        table.add(q.before, "x", marked=False)
        self.assertEqual(short(q, table), Place(3, Counter(x=2)))

    def test_conservative(self) -> None:
        """Check the refusal to displace an already supported origin."""
        s = Support(Counter(x=5, y=4, z=4), "x")
        self.assertEqual(s.check(Counter(x=1, y=2)), "x")
        self.assertEqual(s.check(Counter(y=1, z=2)), "z")
        self.assertEqual(s.check(Counter(other=3)), "x")
        self.assertEqual(s.tied(Counter(y=8)), "x")
        self.assertEqual(Support(Counter(x=1, y=1), "x").tied(Counter(y=2)), "y")
        self.assertEqual(best(Counter({"": 4, "a": 4}), "x"), "")

    def test_transferred(self) -> None:
        """Two distinct names on the same page cannot double the pooled vote."""
        q = Prompt("AL", ("near", "the"), 2)
        table = Longer([q])
        table.add(1, "air line", q.before, "goes")
        table.add(1, "all lakes", q.before, "goes")
        self.assertEqual(table.select(q, None), Place(0, Counter(goes=1)))
        table.add(2, "all lakes", q.before, "goes")
        self.assertEqual(table.select(q, None), Place(3, Counter(goes=2)))
        self.assertEqual(table.select(q, "air line"), Place(0, Counter(goes=1)))
        other = Place(2, Counter(go=2))
        self.assertEqual(table.select(q, "all lakes").change(other, "go"), "goes")
        self.assertEqual(table.select(q, "air line").change(other, "go"), "go")
        with self.assertRaises(ValueError):
            table.add(1, "air line", q.before, "goes")


@unittest.skipUnless(shutil.which("g++"), "Requires a C++20 compiler")
class TestScans(unittest.TestCase):
    """Check sorting, word boundaries and article-wide exclusions on tiny files."""

    def test_articles(self) -> None:
        """Keep the first exact short or full spelling per article."""
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            names = folder / "names"
            names.write_text("0\tAL\tArc Light\n1\tAL\tAll Lakes\n", encoding="utf-8")
            pages = folder / "pages"
            pages.write_text(
                "77 0 2 First\n88 2 4 Other\n99 4 5 Last\n", encoding="utf-8"
            )
            body = folder / "rows"
            body.write_text(
                "Arc Light here\nAL yes AL\nby Arc Light .\nArc Light twice All Lakes\n"
                "1 2 3 4 5 6 7 8 9 AL\n",
                encoding="utf-8",
            )
            for stem, files, expected in (
                (
                    "first",
                    [pages, body],
                    "AL\t0\t1\t0\t\tyes\nAL\t2\t4\t9\t2 3 4 5 6 7 8 9\t\n",
                ),
                (
                    "long",
                    [names, pages, body],
                    "0\t1\t2\t1\tby\t.\n1\t1\t3\t3\tArc Light twice\t\n",
                ),
            ):
                exe = folder / stem
                source = Path(__file__).with_name(stem + ".cpp")
                subprocess.run(
                    [
                        "g++",
                        "-std=c++20",
                        "-Wall",
                        "-Wextra",
                        "-Werror",
                        source,
                        "-o",
                        exe,
                    ],
                    check=True,
                )
                subprocess.run([exe, *files, folder], check=True, capture_output=True)
                self.assertEqual(
                    (folder / "A.tsv").read_text(encoding="utf-8"), expected
                )


if __name__ == "__main__":
    unittest.main()
