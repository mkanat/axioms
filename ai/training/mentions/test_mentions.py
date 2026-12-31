"""Check the complete pipeline with a miniature corpus and hidden continuations."""

# ruff: file-ignore[pytest-unittest-assertion]  # Standard library test suite.

from __future__ import annotations

import subprocess
import unittest
from array import array
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import ClassVar, override

from ai.training.completion.index import build
from ai.training.mentions.edges import METHODS, Label, table
from ai.training.mentions.prepare import (
    OUT,
    WIDTH,
    compile_tool,
    number,
    shapes,
    write_array,
)
from ai.training.mentions.revisit import trials, unseen
from ai.training.mentions.writing import CAST, SITE, Writer, agreement, remaining

PROMPTS = (
    "At River Gate falls rain .",
    "At River banks are flooded .",
    "The North of South , there .",
    "Lake",
    "",
    "At River Gate is red .",
    "Mystery",
)


def fixture(root: Path) -> list[str]:
    """Put pages into two shards with different local numberings."""
    pages = [("River Gate is red .", "At River Gate falls rain .")] * 120
    pages += [("Lake is still .", "")] * 6 + [("The North of South , there .", "")] * 6
    prose = root.parent / "articles"
    prose.mkdir()
    shards = []
    rows: list[str] = []
    for i, batch in enumerate([pages[:64], pages[64:]]):
        lines = [text for pair in batch for text in pair]
        if i:
            # Swap the latter shard's opening page with a later page.
            lines[:2], lines[-2:] = lines[-2:], lines[:2]
        rows.extend(lines)
        raw = prose / f"part{i}"
        raw.write_text("\n".join(lines) + "\n", encoding="utf-8")
        shards.append(prose / str(i))
        build(raw, shards[-1])
    (prose / "train.txt").write_text("\n".join(rows) + "\n", encoding="utf-8")
    subprocess.run([compile_tool("unify", root), root, *shards], check=True)
    shapes(root)
    words = (root / "words").read_text(encoding="utf-8").splitlines()
    ids = {w: i for i, w in enumerate(words)}
    write_array(root / "ends", array("I", range(2, len(rows) + 1, 2)))
    write_array(root / "markers", array("I", [ids["the"], ids["is"], ids[","]]))
    prompts = root / "prompts"
    prompts.mkdir()
    (prompts / "rows").write_text(
        "".join(f"{i}\t{line}\n" for i, line in enumerate(PROMPTS)), encoding="utf-8"
    )
    for w in " ".join(PROMPTS).casefold().split():
        ids.setdefault(w, len(ids))
    number(prompts, ids)
    for stage in ("scan", "origins", "edge", "sample", "cast", "recenter"):
        exe = compile_tool(stage, root)
        args = [prompts] if stage in {"edge", "cast"} else [root, prompts, *shards]
        subprocess.run([exe, *args], check=True)
    return rows


class MentionsTest(unittest.TestCase):
    """Exercise actual C++ predictions and separate Python scoring."""

    obs: ClassVar[Writer]
    sample: ClassVar[Path]
    raw: ClassVar[list[str]]

    @classmethod
    @override
    def setUpClass(cls) -> None:
        """Build one scratch corpus per test run."""
        OUT.mkdir(parents=True, exist_ok=True)
        work = TemporaryDirectory(dir=OUT)
        cls.addClassCleanup(work.cleanup)
        root = Path(work.name) / "mentions"
        cls.raw = fixture(root)
        cls.sample = root / "prompts"
        cls.obs = Writer(cls.sample)

    def test_counts(self) -> None:
        """Compare every span count, page count and flank change to literal rows."""
        source = [r.casefold().split() for r in self.raw]
        k = 0
        for line in PROMPTS:
            tokens = line.casefold().split()
            for i in range(len(tokens)):
                for w in range(1, min(WIDTH + 1, i + 1) + 1):
                    origin = tokens[i + 1 - w : i + 1]
                    observed = [
                        (
                            j // 2,
                            row[b - 1] if b else "",
                            row[b + w] if b + w < len(row) else "",
                        )
                        for j, row in enumerate(source)
                        for b in range(len(row))
                        if row[b : b + w] == origin
                    ]
                    c = 9 * self.obs.ids[(WIDTH + 1) * (k + i) + w - 1]
                    self.assertEqual(self.obs.count(k + i, w), len(observed))
                    self.assertEqual(
                        self.obs.cells[c + 1], len({a for a, _, _ in observed})
                    )
                    varied = sum(
                        bit
                        for bit, index in ((1, 1), (2, 2))
                        if len({t[index] for t in observed}) > 1
                    )
                    self.assertEqual(self.obs.cells[c + 5], varied)
            k += len(tokens) + 1

    def test_hidden_suffix(self) -> None:
        """Changing every future word leaves every writing decision unchanged."""
        a = 1
        b = a + len(PROMPTS[0].split()) + 1
        self.assertEqual(
            self.obs.requests[4 * a : 4 * a + 4], self.obs.requests[4 * b : 4 * b + 4]
        )
        self.assertEqual(
            self.obs.cast[CAST * a : CAST * a + CAST],
            self.obs.cast[CAST * b : CAST * b + CAST],
        )
        self.assertEqual(self.obs.attempt(a).hits[0], 5)
        self.assertEqual(self.obs.attempt(b).hits[0], 0)
        self.assertEqual(self.obs.attempt(a).extra, 1)
        name = METHODS.index("Lead")
        self.assertEqual(self.obs.guesses_at(a)[name], (0, 1))
        self.assertEqual(self.obs.guesses_at(b)[name], (0, 0))

    def test_origins(self) -> None:
        """Use the same row for both edges and test the interior connector."""
        p = 2 * (len(PROMPTS[0].split()) + 1)
        answers = self.obs.guesses_at(p + 2)
        for rule in ("Lead", "Shared", "Begin", "End"):
            self.assertEqual(answers[METHODS.index(rule)], (1, 1))
        self.assertEqual(answers[METHODS.index("Inside")], (2, 1))
        self.assertEqual(answers[METHODS.index("Capital")], (0, 0))
        q = Label(p, 1, 1, 1, 4, 2, tuple(PROMPTS[2].split()), repeated=False)
        self.assertEqual(self.obs.classify(q), "known")
        self.assertEqual(
            self.obs.classify(q._replace(key=len(self.obs.text) - 2, start=0, stop=1)),
            "new_mass",
        )

    def test_donors(self) -> None:
        """Select the midpoint article of each stratum, then its first use."""
        g = self.obs.requests[4]
        first, n, pages = self.obs.pools[3 * g : 3 * g + 3]
        available = [i // 2 + 1 for i, r in enumerate(self.raw) if r.startswith("At ")]
        self.assertEqual((n, pages), (64, 120))
        for i in range(n):
            at = SITE * (first + i)
            page = available[(2 * i + 1) * pages // (2 * n)]
            self.assertEqual(
                tuple(self.obs.sites[at : at + 3]), (page, 2 * page - 1, 1)
            )

    def test_new_origin(self) -> None:
        """A new origin finds other pages and can lose the original context."""
        cases = {t.point: t for t in trials(self.obs, table(self.sample / "transfer"))}
        self.assertEqual((cases[1].n, cases[1].m), (56, 56))
        self.assertTrue(cases[1].changed)
        self.assertEqual(cases[1].hits, (5, 5, 5, 1, 1, 1, 5))

    def test_unseen(self) -> None:
        """A fresh origin can finish a construction absent from every source row."""
        prompt = len(self.obs.text) - 2 - len(PROMPTS[-2].split())
        cases = {t.point: t for t in trials(self.obs, table(self.sample / "transfer"))}
        t = cases[prompt]
        self.assertTrue(unseen(t, self.obs))
        self.assertEqual((t.hits[0], t.hits[3]), (1, 5))
        self.assertFalse(unseen(cases[1], self.obs))

    def test_end(self) -> None:
        """Count a correct End once. Distinguish missing evidence from End."""
        self.assertFalse(self.obs.attempt(len(self.obs.text) - 2).wrote)
        self.assertEqual(remaining((5, 0, 0)), 1)
        self.assertEqual(agreement((5, 0, 0), (5, 0, 4)), 2)
        self.assertEqual(agreement((0, 0), (6, 0)), 0)


if __name__ == "__main__":
    unittest.main()
