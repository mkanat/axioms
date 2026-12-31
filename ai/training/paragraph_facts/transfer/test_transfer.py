"""Test observed frames, repeated changes of origin and scoring offline."""

# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import tempfile
import unittest
from array import array
from collections import Counter
from pathlib import Path

from ai.training.paragraph_facts.learn import Association
from ai.training.paragraph_facts.transfer.discover import Basis, after, patterns
from ai.training.paragraph_facts.transfer.evaluate import Facts, note
from ai.training.paragraph_facts.transfer.extend import (
    TARGET,
    Completion,
    Discovery,
    Earliest,
    Positions,
    predict,
)
from ai.training.paragraph_facts.transfer.generate import Response, write
from ai.training.paragraph_facts.transfer.pairs import neighbors
from ai.training.paragraph_facts.transfer.returning import (
    UNSEEN,
    Evidence,
    aligned,
    connectors,
    visits,
)
from ai.training.paragraph_facts.write import Link, Name, Offer

BASIS = Basis(3, ("rose", "fell"), "at", ("edge", "of"))
LINK = Link(
    Association("rose", 3, 125, 0), "rose", "fell", "risings", "fallings", 1, "at"
)
SHAPE = "{subject} rose at {name0} in {year0} and fell at {name1} in {year1} ."


class Building(unittest.TestCase):
    """Check the definition of an observed sentence and the two sides of a pair."""

    def test_collection(self) -> None:
        """One heading and two neighboring capitalized runs may have different lengths."""
        text = [
            "An",
            "edge",
            "of",
            "North",
            "County",
            "at",
            "East",
            "Point",
            ",",
            "Old",
            "Town",
            ".",
        ]
        self.assertEqual(list(after(text, BASIS.ending)), ["north county"])
        self.assertEqual(list(neighbors(text, "at")), [("east point", ",", "old town")])
        self.assertEqual(
            list(neighbors(["at", "First", ".", "After", "Event"], "at")), []
        )

    def test_sentence(self) -> None:
        """Require the same two earlier spellings in a period-delimited row."""
        sentence = "First Party rose at East Town in 157 and fell at Far in 193 ."
        self.assertEqual(
            patterns(("157 193", sentence, sentence), BASIS), {("01", SHAPE)}
        )
        self.assertEqual(patterns(("157 193", sentence[:-1]), BASIS), set())
        self.assertEqual(patterns(("157 192", sentence), BASIS), set())

    def test_connectors(self) -> None:
        """Duplicating a connector or name on one page adds no vote."""
        text = "1\ta\t-\tb\n1\ta\t-\tc\n2\ta\t,\tc\n3\ta\t,\te\n4\tt\t-\te\n"
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "examples"
            src.write_text(text, encoding="utf-8")
            self.assertEqual(connectors(src, {"a"}), [(",", 2), ("-", 1)])
            rows = aligned(src, ",", {"a": 0})
            self.assertEqual(rows.pages.tolist(), [2, 3])
            self.assertEqual(rows.displace().lasts.tolist(), [2, 1])

    def test_return(self) -> None:
        """Newly admitted names may support another successor only in the next pass."""
        rows = Evidence(
            array("I", range(1, 9)),
            array("I", [0, 1, 2, 2, 2, 1, 3, 3]),
            array("I", [4, 4, 4, 4, 5, 5, 5, 5]),
        )
        marks = visits(rows, bytearray([0, 0, UNSEEN, UNSEEN, UNSEEN, UNSEEN]))
        self.assertEqual(list(marks.first[:4]), [0, 0, 1, 2])
        self.assertEqual(list(marks.last[4:]), [1, 2])
        one_page = rows._replace(pages=array("I", [1] * 8))
        self.assertEqual(set(visits(one_page, bytearray(marks.first)).last), {UNSEEN})


class Use(unittest.TestCase):
    """Move from a supported right occurrence to a previously unknown left one."""

    def test_extension(self) -> None:
        """A repeated neighbor can license a new name even without the usual predecessor."""
        facts = Discovery({"clause": Positions(",", {"town": Earliest(v=1)})}, {})
        test = ("First 191 211 .", "First rose near New Park , Town in 191 .")
        result = predict(test, (), LINK, facts)
        self.assertEqual(result.name(TARGET), "New Park")
        self.assertEqual(result.name("both"), "")
        self.assertEqual(result.name("clause0_expand"), "")
        self.assertEqual(result.name("clause_shift_expand"), "")
        self.assertEqual(result.name("clause_shape_expand"), "New Park")
        self.assertEqual(result.name("lead_" + TARGET), "")

    def test_priority(self) -> None:
        """Among admissible names keep the earlier predecessor preference."""
        known = {"town": Earliest(v=1), "west": Earliest(u=0)}
        memory = Discovery({"clause": Positions(",", known)}, {})
        rows = (
            "First 191 211 .",
            "First rose near New Park , Town in 191 .",
            "Someone rose at West .",
        )
        result = predict(rows, (), LINK, memory)
        self.assertEqual(result.name(TARGET), "West")
        self.assertEqual(result.year(TARGET), "191")

    def test_sentence(self) -> None:
        """A missing field stops a continuation even if another field is available."""
        span = Name("East Side", 0, 2, 0, 0, "")
        x = Completion({"selected": "127"}, {TARGET: Offer(span, 2, None)})
        y = Completion({}, {})
        truncated = write(SHAPE, "An Example", (x, y), TARGET)
        self.assertEqual(
            truncated,
            Response("An Example rose at East Side in 127 and fell at", complete=False),
        )
        self.assertTrue(write(SHAPE, "An Example", (x, x), TARGET).complete)

    def test_scoring(self) -> None:
        """Separate changes with a common city from the different-city test."""
        y = ("1980", "2014")
        key = Facts(("a", "a"), y)
        counts: Counter[str] = Counter()
        note(counts, key, Facts(("a", "b"), y), key)
        self.assertEqual(counts["won"], 1)
        self.assertEqual(counts["four_up"], 1)
        self.assertEqual(counts["other"], 0)
        note(counts, key, key, key)
        self.assertEqual(counts["same"], 1)
        self.assertEqual(counts["different"], 0)


if __name__ == "__main__":
    unittest.main()
