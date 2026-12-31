# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Check continuation from an observed return and from the writer's own proposal."""

from __future__ import annotations

import io
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from ai.training.completion.index import Index, build
from ai.training.recurrence.after.assess import Item, Panel, exposure, proposals
from ai.training.recurrence.after.prepare import Opening, opening
from ai.training.recurrence.ledger import Vote, numbers, records
from ai.training.recurrence.openings import Vocab, read_frames, write
from ai.training.recurrence.survey import compile_program, prepare

FRAME = "is a town . its symbol is"
PIVOT = "the seal of"
LONG = "Upper North Camp Village"


def fixture(root: Path) -> tuple[Vocab, list[Opening]]:
    """Train and write two initial six-position votes."""
    text = root / "train.txt"
    base = root / "index"
    out = root / "tables"
    rows = [
        f"{y} {FRAME} {PIVOT} {y} {after}"
        for y, after in (
            ("Alder", "vale ."),
            ("Black Hill", "township ."),
            ("Clear Hill Lake", "township ."),
        )
    ] + [f"Dale {FRAME} {PIVOT} another place ."]
    text.write_text("\n".join(rows) + "\n", encoding="utf-8")
    with redirect_stdout(io.StringIO()):
        build(text, base)
    prepare(base, out)
    subprocess.run(
        [compile_program("align", root), base, out],
        capture_output=True,
        check=True,
    )
    table = read_frames(out / "frames")
    v = Vocab(base)
    prompts = [f"{x} {FRAME}" for x in ("Moon", LONG)]
    with redirect_stdout(io.StringIO()):
        write(prompts, v, table, out, "demo")
    subprocess.run(
        [compile_program("write", root), base, out, "demo"],
        capture_output=True,
        check=True,
    )
    generated = []
    for d in records(out / "demo.tsv"):
        words = tuple(v.encode(prompts[int(d["row"])]))
        if int(d["cut"]) == len(words):
            generated.append(opening(table, d, words, Vote(*numbers(d["move_vote"]))))
    return v, generated


class Passage(unittest.TestCase):
    """Separate return width, word identity and the original six-position vote."""

    def test_positions(self) -> None:
        """Use a real index with unequal widths, a nonreturn and an early End."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            v, generated = fixture(root)
            self.assertEqual([r.count for r in generated], [2, 3])
            self.assertEqual([r.step for r in generated], [3, 3])
            self.assertEqual([r.width for r in generated], [1, 4])
            path = root / "tables" / "generated"
            path.write_text(
                "".join(r.line() + "\n" for r in generated), encoding="ascii"
            )
            observed = root / "tables" / "observed"
            observed.write_text("", encoding="ascii")
            subprocess.run(
                [
                    compile_program("after/follow", root),
                    root / "index",
                    root / "tables",
                    observed,
                    path,
                ],
                check=True,
            )
            values = list(records(root / "tables" / "generated.next"))
            self.assertEqual(len(values), 2)
            correct = (*v.encode("township ."), 0)
            comparison = {"whole": "", "column": "", "refresh": "", "width": "0"}
            index = Index(root / "index")
            panel = Panel()
            for p, d in zip(generated, values, strict=True):
                self.assertEqual(Opening.parse(p.line()), p)
                self.assertEqual(int(d["span_n"]), 4)
                self.assertEqual(int(d["same_n"]), 3)
                self.assertEqual(int(d["mask_n"]), 4)
                self.assertEqual(int(d["renew_n"]), 3)
                answers = proposals(p, d, comparison)
                self.assertEqual(answers["prior"], correct)
                self.assertEqual(answers["again"], correct)
                first = (*v.encode("vale ."), 0) if p.width == 4 else correct
                self.assertEqual(answers["first"], first)
                item = Item(p, p.visible + correct, clear=True, outputs=answers)
                self.assertEqual(item.agreed, 0 if p.width == 4 else 2)
                self.assertEqual(
                    list(exposure(item, index)), ["new_x", "new_pair", "new_word"]
                )
                panel.add(item)
                # Correct words after a wrong return earn no credit.
                wrong = item._replace(line=(*p.visible[:-1], 2, *correct))
                self.assertFalse(wrong.right)
                panel.add(wrong)
                short = item._replace(line=(*p.visible[: p.cut], 0))
                self.assertLess(short.remaining, 0)
                panel.add(short)
            self.assertEqual((panel.present, panel.right), (6, 2))
            self.assertEqual((panel.farther, panel.beyond["again"]), (2, 1))
            self.assertEqual(panel.scores["again"].full, 2)
            self.assertEqual(panel.scores["again"].six, 0)
            self.assertEqual(panel.scores["first"].one, 1)

    def test_bounds(self) -> None:
        """Supply the observed spelling without any original vote or later word."""
        row = {"w": "2", "row": "0", "frame": "6", "b": "2", "c": "3"}
        p = opening({}, row, (1, 2, 3, 4, 5, 6, 7), None)
        self.assertEqual((p.step, p.count, p.visible[-2:]), (0, 0, (1, 2)))
        with self.assertRaises(ValueError):
            Opening.parse(p.line() + " 1")
        with self.assertRaises(ValueError):
            Opening.parse(p.line()[:-1] + "3")
