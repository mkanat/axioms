# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Compare the two counting procedures on invented answer sets."""

from __future__ import annotations

import json
import unittest
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING
from unittest.mock import patch

from ai.training.inquiries import data, issue, score
from ai.training.inquiries.checks.ledger import Item, methods, output, repeated, replies
from ai.training.inquiries.checks.recount import (
    audit,
    bits,
    compare,
    members,
    panels,
    totals,
)
from ai.training.inquiries.checks.recount import score as recount
from ai.training.inquiries.checks.source import fold

if TYPE_CHECKING:
    from ai.training.inquiries.data import Prompt, Words


def example(i: int, accepted: tuple[Words, ...], q: Words) -> Item:
    """Make nonconsecutive page and question identifiers."""
    return Item(
        2 * (i // 4),
        i // 2,
        ("Fox", "and", "Fox", "A", "big", "fox"),
        q,
        frozenset(accepted),
        frozenset(map(fold, accepted)),
        bool(i % 3 and accepted),
        frozenset({("and",)}) if not accepted else frozenset(),
    )


def script(prompt: Prompt) -> dict[str, Words]:
    """Give each method a distinct pattern of omissions and exchanges."""
    x = int(prompt.question[-1])
    return {
        "one": (("Fox",), ("A",), (), ("fox",))[x % 4],
        "two": (("and",), ("A", "big"), ("Fox",))[x % 3],
        "three": (("A", "big", "fox"), ())[x % 2],
    }


def pack(path: Path, rows: list[object]) -> None:
    """Write source rows on separate lines."""
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            print(json.dumps(row), file=f)
    path.with_suffix(".sha256").write_text(
        f"{issue.digest(path)}  {path}\n", encoding="ascii"
    )


def artificial(base: Path) -> Path:
    """Run the original scorer on a synthetic ledger through its shared interface."""
    options = (
        (("Fox",),),
        (("Fox",), ("A", "big", "fox")),
        (),
        (("A", "big"),),
        (),
        (("and", "Fox"), ("A",)),
        (),
    )
    records = [
        example(i, options[i % len(options)], ("Name", str(i % 7))) for i in range(61)
    ]
    gold = base / "dev" / "gold.jsonl"
    pack(
        gold,
        [
            {
                "article": x.article,
                "title": "sample",
                "qid": str(i),
                "row": x.row,
                "answers": tuple(x.a),
                "raw": [" ".join(w) for w in x.a],
                "plausible": tuple(x.rejected),
                "starts": [x.p.index(w[0]) if x.aligned else None for w in x.a],
                "chars": [0] * len(x.a),
                "plausible_chars": [0] * len(x.rejected),
            }
            for i, x in enumerate(records)
        ],
    )
    pack(base / "dev" / "requests.jsonl", [(x.p, x.q) for x in records])
    pack(base / "train" / "examples.jsonl", [])
    folder = base / "sample" / "dev"
    with (
        patch.object(data, "ROOT", base),
        patch.object(issue, "ROOT", base),
        patch.object(score, "ROOT", base),
    ):
        issue.publish(folder, "dev", script)
        score.evaluate(
            folder, "dev", (("one", "two"), ("two", "three"), ("three", "one"))
        )
    return folder


class Counting(unittest.TestCase):
    """Check combined measures against examples with known answers."""

    def test_binary(self) -> None:
        """Cross byte, word and integer boundaries."""
        for n in (0, 1, 7, 8, 31, 32, 63, 64, 1025):
            for stride in (1, 2, 5):
                a = list(range(0, n, stride))
                self.assertEqual(members(bits(i in a for i in range(n))), a)

    def test_several_choices(self) -> None:
        """Count prefix agreement with multiple annotations."""
        x = example(2, (("A",), ("A", "big", "fox")), ("Which",))
        for w in [
            ("A",),
            ("A", "big"),
            ("a",),
            (),
            ("Fox",),
            ("A", "big", "wolf"),
            ("A", "big", "fox"),
        ]:
            d = totals(recount([x], [w]), 1)
            self.assertEqual(d["exact"], int(w in x.a))
            if w == ("A", "big"):
                self.assertEqual((d["too_short_prefix"], d["too_long_prefix"]), (1, 1))
            if not w:
                self.assertEqual((d["through"], d["silent_unavailable"]), (0, 0))
            if w == ("a",):
                self.assertEqual((d["exact"], d["folded"]), (0, 1))

    def test_directions(self) -> None:
        """Keep both effects when different article totals cancel."""
        rows = [example(i, (("Fox",),), ("Question",)) for i in range(8)]
        words: list[Words] = [("Fox",) if i < 4 else () for i in range(8)]
        a = recount(rows, words)
        b = recount(rows, words[::-1])
        v, pages = compare(a, b, panels(rows)["all"])
        self.assertEqual((v["up_exact"], v["down_exact"]), (1, 1))
        self.assertEqual((v["max_exact"], v["min_exact"]), (4, -4))
        self.assertEqual(pages["0"]["win_exact"], 4)
        self.assertEqual(pages["2"]["lose_exact"], 4)
        self.assertEqual(repeated(rows), [list(range(8))])

    def test_products(self) -> None:
        """Check every ordered choice of short replies and capitalization."""
        pool = [tuple(x) for k in range(4) for x in product(("A", "a", "1"), repeat=k)]
        rows = []
        words = []
        for i, (a, b) in enumerate(product(pool, repeat=2)):
            rows.append(example(i, (a,) if a else (), ("Name", str(i))))
            words.append(b)
        v = totals(recount(rows, words), bits(True for _ in rows))
        self.assertEqual(v["exact"], len(pool) - 1)
        self.assertEqual(v["silent_unavailable"], 1)
        self.assertEqual(v["available"], len(pool) * (len(pool) - 1))
        self.assertEqual(v["n"], len(pool) ** 2)

    def test_full(self) -> None:
        """Reproduce all common scores and reject altered results."""
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            folder = artificial(base)
            checked = audit(folder, "dev", base)
            self.assertEqual(checked["writers"], 3)
            self.assertEqual(checked["contrasts"], 3)
            self.assertEqual(checked["groups"], 7)
            with (folder / "articles.tsv").open("a", encoding="ascii") as f:
                print("extra", file=f)
            with self.assertRaises(ValueError):
                audit(folder, "dev", base)
            with (folder / "one.jsonl").open("a", encoding="ascii") as f:
                print("[]", file=f)
            with self.assertRaises(ValueError):
                methods(folder, "dev", base)

    def test_bad(self) -> None:
        """Refuse malformed answers, extra rows and prompt inconsistency."""
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "out.jsonl"
            for words in (["a b"], [""], {"a": "b"}, ["\t"], [5]):
                pack(p, [words])
                with self.assertRaises(ValueError):
                    list(output(p))
            pack(p, [["A"], ["a"]])
            with self.assertRaises(ValueError):
                replies(p, 2, [[0, 1]])
            with self.assertRaises(ValueError):
                replies(p, 3, [])
