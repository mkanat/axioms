# ruff: file-ignore[pytest-unittest-assertion]
"""Reproduce a complete supplemental contrast on an invented miniature corpus."""

from __future__ import annotations

import json
import unittest
from contextlib import ExitStack
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

from ai.training.corpus.descriptions.build import Table
from ai.training.descriptions.order.delete import contrast, reserve
from ai.training.descriptions.order.delete.prepare import SEED
from ai.training.descriptions.order.prepare import observed


def miniature(folder: Path) -> None:
    """Build synthetic pages with increasing ordinals and predictable omissions."""
    rng = Random(SEED)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    words = [("a" if rng.randrange(2) == 0 else "z") + str(i) for i in range(6)]
    rows = [("skip a", "skip a"), ("skip b", "skip b"), ("q q r", "q q r")]
    for i, w in enumerate(words):
        anchor = "k" if i < 3 else "m"
        other = words[:3] if anchor == "k" else words[3:]
        prose = " ".join((anchor, w, *(term for term in other if term != w)))
        rows.append((prose, w + " " + anchor))
    with ExitStack() as stack:
        prose_table = Table(stack, folder / "train.first")
        labels = Table(stack, folder / "train.clean")
        reserve_rows = []
        for i, (p, q) in enumerate(rows):
            prose_table.add((p + "\n").encode())
            labels.add((q + "\n").encode())
            reserve_rows.append(f"{i}\t" + observed(i, p, q).line(hidden=False))
    (folder / "reserved").write_text("".join(reserve_rows), encoding="utf-8")
    (folder / "reserve.paired.gold").write_text(
        "0\tskip a\n1\tskip b\n", encoding="utf-8"
    )
    teachers = [(f"{a} {w}", f"{w} {a}") for w in ("amber", "red") for a in ("k", "m")]
    (folder / "teach").write_text(
        "".join(
            observed(i, p, q).line(hidden=False) for i, (p, q) in enumerate(teachers)
        ),
        encoding="utf-8",
    )


class EndToEnd(unittest.TestCase):
    """Check exclusion, selection, missing references and both completed answers."""

    def test_original(self) -> None:
        """The writer gets exactly one anonymous request per unique article."""
        with TemporaryDirectory() as name:
            folder = Path(name)
            miniature(folder)
            out = folder / "study"
            reserve.prepare(folder, folder, out)
            result = json.loads((out / "reserve.json").read_text(encoding="utf-8"))
            self.assertEqual(result["questions"], 4)
            self.assertEqual(result["repeated"], 1)
            self.assertEqual(result["already_matched"], 2)
            self.assertEqual(result["eligible"], 6)
            self.assertEqual(result["both"], 2)
            self.assertEqual(result["once"], 2)
            gold = out / "reserve.gold"
            links = out / "reserve.links"
            reference = gold.read_bytes()
            members = links.read_bytes()
            gold.unlink()
            links.unlink()
            contrast.write(out, folder)
            gold.write_bytes(reference)
            links.write_bytes(members)
            contrast.score(out)
            contrast.audit(out, folder)
            rows = (out / "reserve.pairs.tsv").read_text(encoding="utf-8")
            self.assertIn("both\tgeneric\t2\t2\t0\t0\t2\t0\t0", rows)
            self.assertIn("once\tgeneric\t2\t2\t0\t0\t2\t0\t0", rows)
            self.assertIn("both\tliteral\t2\t0\t0\t2", rows)
