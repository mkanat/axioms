# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Exercise trial boundaries and rejection of malformed blind packets and responses."""

from __future__ import annotations

import unittest
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import override

from ai.training.simple.reading.audit.assignments import (
    Owner,
    Row,
    allocate,
    assignment,
    coverage,
    inspect,
    requests,
    responses,
    validate,
)
from ai.training.simple.reading.audit.inputs import (
    DATA,
    Item,
    Opening,
    completions,
    response,
)
from ai.training.simple.reading.audit.numbers import choose
from ai.training.simple.reading.audit.selection import descriptions

WORK = DATA / "reading" / "audit"


class TestReplay(unittest.TestCase):
    """Create synthetic ledgers and tickets with no access to reading data."""

    @override
    def setUp(self) -> None:
        """Confine all temporary fixtures to the audit scratch directory."""
        WORK.mkdir(parents=True, exist_ok=True)
        self.folder = Path(self.enterContext(TemporaryDirectory(dir=WORK)))

    def test_restriction(self) -> None:
        """A repeated opening word, including after folding, always leaves a gap."""
        line = "A Castle ( name castle their first large fort"
        self.assertEqual(
            descriptions(line), (line.casefold(), "· · · · · their first large fort")
        )
        self.assertIsNone(descriptions(line.replace("large", "Large")))
        self.assertIsNone(descriptions("name " * 93 + "their first large fort"))

    def test_intervention(self) -> None:
        """Only a unique four-digit token at or before position 36 can be marked."""
        row = Opening("2001 2002 2002 2003", "in " * 35 + "2001 and 2003", clean=True)
        key = "dev.same.0"
        case = choose(key, row)
        if case is None:
            self.fail("Expected one eligible site")
        display = case.display(row, "neither")
        self.assertEqual(
            display.options["exchange_y"],
            ("2003 2002 2002 2001", "in " * 35 + "⟦2003⟧ and …"),
        )
        self.assertEqual(
            display.options["withhold_x"],
            ("□ 2002 2002 □", "in " * 35 + "⟦2001⟧ and …"),
        )
        self.assertIsNone(choose(key, row._replace(simple="by " + row.simple)))
        self.assertIsNone(choose(key, row._replace(source=row.source + " 2003")))
        self.assertIsNone(choose(key, row._replace(clean=False)))

    def test_writer_stops(self) -> None:
        """A pass supplies no display, whereas a deliberate stop is visible."""
        full = " ".join(["word"] * 36)
        self.assertIsNone(response("", "pass"))
        self.assertEqual(response("", "end"), ("", "end"))
        self.assertEqual(response(full, "limit"), (full, "limit"))
        for words, stop in (
            ("done", "pass"),
            (full, "end"),
            ("", "limit"),
            ("a  b", "end"),
            (full + " extra", "limit"),
        ):
            with self.assertRaises(ValueError):
                response(words, stop)

    def test_ledger(self) -> None:
        """Missing and duplicated writers must fail before sampling."""
        pages = {"dev.same.0": Opening("before", "after", clean=True)}
        source = self.folder / "writers.tsv"
        row = "0\t0\tcopy\tend\tword\n"
        for count in (1, 2):
            source.write_text(
                "page\tcut\tmethod\tstop\twords\n" + row * count, encoding="utf-8"
            )
            with self.assertRaises(ValueError):
                completions(source, "dev", pages)

    def test_readers(self) -> None:
        """All articles represented by a repeated display constrain both readers."""
        identical = ("", "same", "end")
        items = [
            Item(
                f"dev.same.{i}",
                "random_0",
                {
                    "copy": identical,
                    "base": identical,
                    "target": None,
                    "paired": ("", str(i), "end"),
                },
            )
            for i in range(8)
        ]
        packets = allocate("flow", items)
        coverage(items, packets)
        shared = [p for p in packets if any(q.text == identical for q in p)]
        self.assertEqual([len(p) for p in shared], [1, 1])
        self.assertEqual(sum(map(len, packets)), 18)
        self.assertEqual(sum(map(len, allocate("flow", items, original=True))), 32)
        with self.assertRaises(ValueError):
            allocate("flow", [*items, items[0]])
        extra = next(p[0] for p in packets if p and p[0].text != identical)
        shared[0].append(extra._replace(ticket="new"))
        with self.assertRaisesRegex(ValueError, "Repeated article"):
            coverage(items, packets)
        shared[0].pop()
        shared[0].clear()
        with self.assertRaisesRegex(ValueError, "Incomplete coverage"):
            coverage(items, packets)

    def test_rating_codes(self) -> None:
        """Check all rubric restrictions as well as missing, extra and reordered tickets."""
        for view, yes, no in (
            ("visible", "S\tK", "S\tT"),
            ("hidden", "U\tK", "U\tA"),
            ("flow", "0\tP", "3\tP"),
            ("grounding", "1\t1\t1\tS", "0\t1\t0\tS"),
            ("grounding", "0\t1\t1\tU", "1\t0\t0\tU"),
            ("number", "C", "CC"),
            ("balanced", "U", "X"),
        ):
            lines = ["a\t" + yes, "b\t" + yes]
            validate(view, lines, ["a", "b"])
            for corrupt in (
                ["a\t" + no, lines[1]],
                lines[:1],
                lines[::-1],
                [lines[0]] * 2,
                [*lines, lines[1]],
            ):
                with self.assertRaises(ValueError):
                    validate(view, corrupt, ["a", "b"])

    def test_grounding(self) -> None:
        """A repeated bare reply forces distinct readers even when every source differs."""
        items = [
            Item(f"dev.same.{i}", "random_0", {"target": (str(i), "", "same", "end")})
            for i in range(65)
        ]
        packets = allocate("grounding", items[:64])
        coverage(items[:64], packets)
        self.assertEqual(list(map(len, packets)), [1] * 128)
        with self.assertRaisesRegex(ValueError, "Fewer than two"):
            allocate("grounding", items)
        (self.folder / "assignment.tsv").write_bytes(
            b"reader\tticket\tarticle\tmethods\n"
        )
        with self.assertRaisesRegex(ValueError, "Wrong private assignment"):
            assignment(self.folder, packets)

    def test_request(self) -> None:
        """Check the task name, the rubric, the submitted ratings and the answer digest."""
        folder = self.folder / "ratings" / "dev" / "hidden"
        folder.mkdir(parents=True)
        task = sha256(b"simple-read-v1\treading\tdev\thidden\t0").hexdigest()[:12]
        base = self.folder / "requests"
        packet = base / task
        packet.mkdir(parents=True)
        view = b'{"ticket":"a","first":"first","second":"second"}\n'
        answer = b"a\tD\tT\n"
        (self.folder / "relation.md").write_bytes(b"rubric")
        (packet / "instructions.md").write_bytes(b"rubric")
        (packet / "cases.jsonl").write_bytes(view)
        (packet / "judgments.tsv").write_bytes(answer)
        (folder / "r00.tsv").write_bytes(answer)
        (folder / "readers.tsv").write_text(
            f"reader\ttask\tdigest\n00\t{task}\t{sha256(answer).hexdigest()}\n",
            encoding="ascii",
        )
        packets = [[Row("a", ("first", "second"), (Owner("abc", ("x",), 0),))]]
        responses(folder, "hidden", packets)
        requests(folder, base, packets)
        (packet / "judgments.tsv").write_bytes(b"a\tU\tU\n")
        with self.assertRaisesRegex(ValueError, "Wrong judgments"):
            requests(folder, base, packets)
        (packet / "assignment.tsv").write_bytes(b"leak")
        with self.assertRaisesRegex(ValueError, "Unexpected request files"):
            requests(folder, base, packets)

    def test_files(self) -> None:
        """Reject an extra label in a packet even if its digest has been recomputed."""
        row = Row("a", ("source", "claim"), (Owner("abc", ("x",), 0),))
        packet = self.folder / "p00.jsonl"
        ratings = self.folder / "r00.tsv"
        ratings.write_text("a\tS\n", encoding="ascii")
        responses(self.folder, "number", [[row]])
        ratings.write_text("a\tS\na\tS\n", encoding="ascii")
        with self.assertRaises(ValueError):
            responses(self.folder, "number", [[row]])
        data = b'{"ticket":"a","source":"source","claim":"claim","method":"x"}\n'
        packet.write_bytes(data)
        (self.folder / "packets.sha256").write_text(
            f"{sha256(data).hexdigest()}  p00.jsonl\n", encoding="ascii"
        )
        with self.assertRaisesRegex(ValueError, "Packet changed"):
            inspect("number", [[row]], self.folder)


if __name__ == "__main__":
    unittest.main()
