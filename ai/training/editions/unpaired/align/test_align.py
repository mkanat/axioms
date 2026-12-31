# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Check independent ordering, discovery, controls and export without corpus data."""

from __future__ import annotations

import tempfile
import unittest
from collections import Counter
from fractions import Fraction
from pathlib import Path
from typing import TYPE_CHECKING, ClassVar, override

from ai.training.editions.discover.bridges import read
from ai.training.editions.discover.common import lines
from ai.training.editions.discover.trace import Rule, importance
from ai.training.editions.unpaired.align.audit import changes
from ai.training.editions.unpaired.align.explain import explain
from ai.training.editions.unpaired.align.run import (
    CONDITIONS,
    CORE,
    discover,
    export,
    letters,
    prepare,
)

if TYPE_CHECKING:
    from ai.training.editions.discover.common import Positions, Words
    from ai.training.editions.unpaired.align.run import Pair

BASE = (
    "oak red SWAN near glass .",
    "maple red swan near grass !",
    "willow red swan beyond river .",
    "elm red swan across river ?",
    "pond red hill deep sky .",
    "park red moon high dawn .",
)
LEFT = (
    *BASE,
    "Red swan !",
    "Birch leaf !",
    "BIRCH leaf !",
    "birch leaf ?",
    "green tree .",
    "West north SOUTH east",
    "coal plant tree",
    "oak common",
    "4 !",
    *(["common ."] * 240),
)
RIGHT = (
    *(["common ?"] * 245),
    *(
        s.casefold().replace("red", "black").replace("swan", "crow")
        for s in reversed(BASE)
    ),
    "black crow ?",
    "birch leaf .",
    "green tree !",
    "green tree .",
    "east south north west",
    "coals planted trees",
    "oak common",
)


def both(scores: dict[Pair, Fraction], *, forward: bool) -> set[Pair]:
    """Keep every unique highest score with either coordinate held fixed."""
    slot = 0 if forward else 1
    selected = set()
    for fixed in {p[slot] for p in scores}:
        eligible = [p for p in scores if p[slot] == fixed]
        best = max(scores[p] for p in eligible)
        tied = [p for p in eligible if scores[p] == best]
        if len(tied) == 1:
            selected.add(tied[0])
    return selected


def projected(out: Path, name: str) -> tuple[list[Words], list[Words]]:
    """Reproduce the two controls that change within-passage token order."""
    a, b = (lines(out / f"{s}.txt", "full", 0) for s in ("left", "right"))
    if name == "mirror":
        return a, [r[::-1] for r in b]
    if name == "words":
        order = list(dict.fromkeys(w for r in (*a, *b) for w in r))
        a = [tuple(sorted(r, key=order.index)) for r in a]
        b = [tuple(sorted(r, key=order.index)) for r in b]
    return a, b


def replay(out: Path, name: str, *, uniform: bool = False) -> dict[Pair, Positions]:
    """Check each potentially eligible pair without posting-list pruning."""
    a, b = projected(out, name)
    link_name = {
        "second": "edge",
        "third": "again",
        "flat": "edge",
        "forward": "edge",
        "backward": "edge",
    }.get(name, name)
    path = out / f"{name if uniform else link_name}.words"
    links = read(path) if path.exists() else set()
    rule = Rule(
        "order" if uniform or name in {"flat", "order"} else "literal",
        links,
        *importance(a, b),
    )
    x, y = (Counter(w for r in rows for w in set(r)) for rows in (a, b))
    narrow = {w for w, f in (x | y).items() if uniform or 32 * f <= max(len(a), len(b))}
    scores = {}
    paths = {}
    for i, left in enumerate(a):
        if len(set(left)) < 2:
            continue
        for j, right in enumerate(b):
            if len(set(right)) < 2:
                continue
            result = rule.compare(left, right)
            marks = {
                (left[p], right[q])
                for p, q in result.path
                if left[p] in narrow and right[q] in narrow
            }
            if min(len({m[k] for m in marks}) for k in (0, 1)) >= 2:
                scores[(i, j)] = Fraction(result.score, result.total)
                paths[(i, j)] = result.path
    selected = set(scores)
    if name != "backward":
        selected &= both(scores, forward=True)
    if name != "forward":
        selected &= both(scores, forward=False)
    return {p: paths[p] for p in selected}


class Unpaired(unittest.TestCase):
    """Run both binaries once on an asymmetric pair of spelling lists."""

    out: ClassVar[Path]
    selections: ClassVar[dict[str, list[Pair]]]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Include duplicate projections and an observation with no alphabetic word."""
        temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temporary.cleanup)
        root = Path(temporary.name)
        left, right = root / "x", root / "q"
        left.write_text("\n".join(LEFT) + "\n", encoding="utf-8")
        right.write_text("\n".join(RIGHT) + "\n", encoding="utf-8")
        cls.out = root / "observations"
        cls.selections = discover(left, right, cls.out)

    def test_exhaustive(self) -> None:
        """An independent all-pairs calculation must recover all selected paths."""
        self.assertEqual(tuple(self.selections), CONDITIONS)
        for name in CONDITIONS:
            found = {}
            with (self.out / f"{name}.rows").open(encoding="ascii") as f:
                for line in f:
                    i, j, *z = map(int, line.split())
                    found[(i, j)] = tuple(zip(z[::2], z[1::2], strict=True))
            self.assertEqual(found, replay(self.out, name), name)

    def test_whole_export(self) -> None:
        """Full casefolded punctuation, multiplicity and tuple order survive export."""
        a, b = (
            sorted(tuple(s.casefold().split()) for s in rows) for rows in (LEFT, RIGHT)
        )
        for name, pairs in self.selections.items():
            expected = sorted((a[i], b[j]) for i, j in pairs)
            text = "".join(f"{' '.join(x)}\t{' '.join(y)}\n" for x, y in expected)
            ids = "".join(f"{i}\t{j}\n" for i, j in pairs)
            self.assertEqual(
                (self.out / f"{name}.tsv").read_text(encoding="utf-8"), text
            )
            self.assertEqual(
                (self.out / f"{name}.ids").read_text(encoding="ascii"), ids
            )

    def test_recursion(self) -> None:
        """Align two short passages without any literal agreement after learning."""
        text = "red swan !\tblack crow ?\n"
        self.assertNotIn(text, (self.out / "first.tsv").read_text(encoding="utf-8"))
        self.assertIn(text, (self.out / "second.tsv").read_text(encoding="utf-8"))
        records = [r for r in changes(self.out) if r.stage == "second" and not r.common]
        self.assertEqual(len(records), 1)
        row = records[0]
        self.assertEqual((row.event, row.cause, row.added), ("gain", "eligible", 2))

    def test_ties(self) -> None:
        """Punctuation and literal repeat count cannot decide tied candidates."""
        for method in CORE:
            sample = (self.out / f"{method}.tsv").read_text(encoding="utf-8")
            self.assertNotIn("birch leaf", sample)
            self.assertNotIn("green tree", sample)
            self.assertNotIn("oak common", sample)
        self.assertEqual(
            (self.out / "forward.tsv")
            .read_text(encoding="utf-8")
            .count("\tbirch leaf .\n"),
            3,
        )
        self.assertEqual(
            (self.out / "backward.tsv")
            .read_text(encoding="utf-8")
            .count("green tree .\t"),
            2,
        )

    def test_selected_origin(self) -> None:
        """A necessary origin can still be insufficient on its own."""
        a, b = projected(self.out, "first")
        i = a.index(("red", "swan"))
        j = b.index(("black", "crow"))
        trace = self.out / "trace"
        trace.write_text(
            f"gain 1 candidate chains\nlearned red black 6 14\nleft {i} red swan !\nright {j} black crow ?\n",
            encoding="utf-8",
        )
        lines = list(explain(self.out, trace))
        self.assertIn("learned red black 6/14", lines)
        self.assertIn("literal 0/28 eligible 0 chosen 0", lines)
        self.assertIn("second 14/28 eligible 1 chosen 1", lines)
        self.assertIn("alone 7/28 eligible 0 chosen 0", lines)
        self.assertIn("without 7/28 eligible 0 chosen 0", lines)

    def test_order(self) -> None:
        """Reversed rows must be recognizable on the reversal and unordered tests."""
        text = "west north south east\teast south north west\n"
        self.assertNotIn(text, (self.out / "first.tsv").read_text(encoding="utf-8"))
        for name in ("mirror", "words"):
            self.assertIn(text, (self.out / f"{name}.tsv").read_text(encoding="utf-8"))


class Boundaries(unittest.TestCase):
    """Exercise malformed input and unique spelling selection."""

    def test_letters(self) -> None:
        """Two equally long completions cannot both be reciprocal best."""
        self.assertEqual(letters({"stem"}, {"stems", "stemy"}), set())
        self.assertEqual(
            letters({"class"}, {"class", "classes"}), {("class", "classes")}
        )

    def test_empty(self) -> None:
        """Refuse an empty original passage before projecting."""
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            (base / "raw").write_text("x\n\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "nonempty"):
                prepare(base / "raw", base / "projected")

    def test_repeated(self) -> None:
        """Never silently emit a repeated reciprocal selection."""
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            (base / "first.rows").write_text("0\t0\t1 1\n0\t1\t1 1\n", encoding="ascii")
            with self.assertRaisesRegex(ValueError, "Repeated left"):
                export(base, "first", [("x",)], [("x",), ("y",)])
