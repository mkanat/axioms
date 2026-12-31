# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Check sealing, paired comparisons and token-level endings on invented rows."""

from __future__ import annotations

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING
from unittest.mock import patch

from ai.training.inquiries import data, issue, score
from ai.training.inquiries.data import Prompt, tokenize
from ai.training.inquiries.score import Gold, measure

if TYPE_CHECKING:
    from ai.training.inquiries.data import Words

PLACE = Prompt(tokenize("Mira came to Blue Lake."), tokenize("Where?"))


def accepted() -> Gold:
    """Allow either complete sequence as an answer."""
    return Gold(
        3,
        25,
        "Water",
        "17",
        (("Blue", "Lake"), ("Lake",)),
        (),
        (3, 4),
        ("Blue Lake", "Lake"),
        (13, 18),
        (),
    )


def denied() -> Gold:
    """Mark the tempting wrong interval apart from a legitimate answer."""
    return Gold(4, 26, "Place", "18", (), (("Blue", "Lake"),), (), (), (), (13,))


def emit(root: Path, filename: str, lines: list[str]) -> None:
    """Supply a source file in the expected order."""
    path = root / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(f"{line}\n" for line in lines), encoding="utf-8")
    path.with_suffix(".sha256").write_text(
        f"{issue.digest(path)}  {path}\n", encoding="ascii"
    )


def choose(prompt: Prompt) -> dict[str, Words]:
    """Give one writer a short answer and the other a correct answer or a lure."""
    return {"full": prompt.passage[3:5], "short": prompt.passage[3:4], "none": ()}


class Trial(unittest.TestCase):
    """Score an entire fixed panel without any reference data in the writer."""

    def source(self, *, repeat: bool = False) -> Path:
        """Make two visible inputs and one training example."""
        root = Path(self.enterContext(TemporaryDirectory()))
        for module in (data, issue, score):
            self.enterContext(patch.object(module, "ROOT", root))
        second = PLACE if repeat else Prompt(PLACE.passage, ("Why", "?"))
        emit(
            root,
            "train/examples.jsonl",
            [json.dumps((PLACE.passage, PLACE.question, ("Lake",)))],
        )
        emit(root, "dev/requests.jsonl", [json.dumps(PLACE), json.dumps(second)])
        emit(
            root,
            "dev/gold.jsonl",
            [json.dumps(g._asdict()) for g in (accepted(), denied())],
        )
        return root / "trial" / "dev"

    def test_writing(self) -> None:
        """Check both outcomes for a human question with two possible answers."""
        q = PLACE
        g = accepted()
        self.assertEqual(measure(q, g, ("Lake",))["through"], 1)
        self.assertEqual(measure(q, g, ("Blue",))["too_short_prefix"], 1)
        self.assertEqual(measure(q, g, ("Lake", "."))["too_long_prefix"], 1)
        self.assertEqual(measure(q, g, ("blue", "lake"))["exact"], 0)
        self.assertEqual(measure(q, g, ("blue", "lake"))["folded"], 1)
        self.assertEqual(measure(q, g, ("Lake", "Blue"))["in_passage"], 0)
        self.assertEqual(measure(q, g, ("Blue", "Lake"))["first_two"], 1)

    def test_silence(self) -> None:
        """A refusal counts only against the right target."""
        q = PLACE
        g = denied()
        self.assertEqual(measure(q, g, ())["exact"], 0)
        self.assertEqual(measure(q, g, ())["through"], 1)
        self.assertEqual(measure(q, g, ("Blue", "Lake"))["plausible"], 1)
        self.assertEqual(measure(q, g, ("Blue", "Lake"))["answerability"], 0)
        self.assertEqual(measure(q, accepted(), ())["through"], 0)

    def test_comparisons(self) -> None:
        """Verify article directions and both wins and losses on unchanged requests."""
        folder = self.source()
        issue.publish(folder, "dev", choose)
        pairs = (("full", "none"), ("full", "short"))
        out, delta, articles = score.tally(folder, "dev", pairs)
        self.assertEqual(out[("all", "full")]["exact"], 1)
        self.assertEqual(out[("all", "short")]["first"], 1)
        self.assertEqual(out[("all", "none")]["silent_unavailable"], 1)
        c = delta[("all", "full", "none")]
        for k in ("win", "lose", "up", "down"):
            self.assertEqual(c[k + "_through"], 1)
        self.assertEqual(articles[("available", "full", "short", "3")]["win_exact"], 1)
        self.assertEqual(delta[("all", "full", "short")]["changed"], 2)
        self.assertEqual(delta[("all", "full", "none")]["min_through"], -1)
        score.evaluate(folder, "dev", pairs)
        for k in ("outcomes.tsv", "pairs.tsv", "articles.tsv", "scored.sha256"):
            self.assertTrue((folder / k).is_file())

    def test_source(self) -> None:
        """Changing the sealed inputs blocks scoring."""
        folder = self.source()
        issue.publish(folder, "dev", choose)
        data.request_path("dev").write_text("[]", encoding="utf-8")
        with self.assertRaises(ValueError):
            score.tally(folder, "dev")

    def test_modified(self) -> None:
        """A post-hoc change in words is detectable before scoring."""
        folder = self.source()
        issue.publish(folder, "dev", choose)
        with (folder / "none.jsonl").open("a", encoding="utf-8") as f:
            print("[]", file=f)
        with self.assertRaises(ValueError):
            score.tally(folder, "dev")
        issue.seal(folder, "dev", ("none",))
        with self.assertRaises(ValueError):
            score.tally(folder, "dev")

    def test_missing(self) -> None:
        """An omitted trial does not count as abstaining."""
        folder = self.source()
        issue.publish(folder, "dev", choose)
        (folder / "short.jsonl").write_text("[]\n", encoding="utf-8")
        issue.seal(folder, "dev", ("short",))
        with self.assertRaises(ValueError):
            score.tally(folder, "dev")

    def test_same_input(self) -> None:
        """Force a consistent answer on identical visible requests."""
        folder = self.source(repeat=True)
        issue.publish(folder, "dev", choose)
        (folder / "short.jsonl").write_text('["Blue"]\n["Lake"]\n', encoding="utf-8")
        issue.seal(folder, "dev", ("short",))
        with self.assertRaises(ValueError):
            score.tally(folder, "dev")

    def test_invalid(self) -> None:
        """Every method must name a legal file, and blanks cannot occupy positions."""
        folder = self.source()
        for k in ("../", "-option", "", "a/b"):

            def illegal(_p: Prompt, key: str = k) -> dict[str, Words]:
                return {key: ()}

            with self.assertRaises(ValueError):
                issue.publish(folder, "dev", illegal)
        self.assertFalse(issue.usable(("",)))
        self.assertFalse(issue.usable(("Blue Lake",)))
        self.assertTrue(issue.usable(()))
