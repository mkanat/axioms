# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Verify blinded, balanced assignment and exact vote linkage on invented records."""

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.simple.shapes.panel import READERS, Index, Sample
from ai.training.simple.shapes.readback import (
    Reading,
    check_archive,
    collect,
    mapping,
    names,
    organize,
    read,
    summarize,
    tally,
    verify,
)


def sample() -> Sample:
    """Give each subject two distinct wordings, one duplicate and one abstention."""
    data = Sample()
    for n in range(27):
        case = f"q{n}"
        prompt = ((case, "saw", "two", "cats", "."), 1)
        for label, y in (
            ("ref", ("two", "cats", ".")),
            ("same", ("two", "cats", ".")),
            ("changed", ("three", "cats", ".")),
            ("skip", None),
        ):
            row = Index(case, "prompts", "topic", "join", label, "-")
            data.add(case, row, prompt, y)
    return data


def annotate(folder: Path) -> None:
    """Write a small deterministic set of binary votes with known outcomes."""
    dest = folder / "answers"
    dest.mkdir()
    for k in names():
        lines = (folder / f"{k}.tsv").read_text(encoding="utf-8").splitlines()
        with (dest / f"{k}.tsv").open("w", encoding="utf-8") as out:
            for line in lines[1:]:
                uid, _, _, text = line.split("\t")
                same = int(text.startswith("two"))
                print(uid, 1, same, int(k[1] == "3"), sep="\t", file=out)


class TestPanel(unittest.TestCase):
    """Disallow reading or voting twice on the same subject."""

    def test_assignment(self) -> None:
        """Each arm gets every candidate once and subjects are distinct per reader."""
        answers = sample()
        self.assertEqual(len(answers.index), 108)
        for arm in range(READERS):
            packets = answers.packets(arm)
            self.assertEqual(sum(map(len, packets)), 54)
            self.assertLessEqual(max(map(len, packets)) - min(map(len, packets)), 1)
            for packet in packets:
                self.assertEqual(len({r.source for r in packet}), len(packet))

    def test_majority(self) -> None:
        """Two majorities need not agree on the conjunction."""
        notes = [
            Reading("b101", "z", 1, 1, 0),
            Reading("b201", "z", 1, 0, 0),
            Reading("b301", "z", 0, 1, 0),
        ]
        c = tally(notes)
        self.assertEqual((c.natural, c.meaning, c.both, c.strict), (1, 1, 0, 0))
        with self.assertRaises(ValueError):
            tally(notes[:2])
        with self.assertRaises(ValueError):
            tally([notes[0], notes[0], notes[2]])

    def test_archive(self) -> None:
        """Recompute votes and disagreements from the anonymous index alone."""
        with TemporaryDirectory() as folder:
            root = Path(folder)
            panel, archive = root / "private", root / "public"
            sample().save(panel)
            annotate(panel)
            collect(panel, archive, verify_only=False)
            collect(panel, archive, verify_only=True)
            check_archive(panel, archive)
            keys = mapping(archive / "mapping.tsv")
            votes = summarize(keys, read(archive / "votes.tsv"))
            card = organize(keys, votes)[("prompts", "authored", "join")]
            self.assertEqual(card.results["same"]["strict"], 27)
            self.assertEqual(card.results["same"]["unanimous"], 0)
            self.assertEqual(card.results["ref"]["natural"], 27)
            self.assertEqual(card.results["skip"]["acted"], 0)
            self.assertEqual(card.paired[("ref", "same")]["same"], 27)
            self.assertEqual(card.paired[("changed", "same")]["lost"], 27)
            self.assertEqual(card.paired[("same", "skip")]["won_given_both"], 0)

    def test_order(self) -> None:
        """Reject reversed judgments and altered packets even at unchanged lengths."""
        with TemporaryDirectory() as folder:
            root = Path(folder)
            sample().save(root)
            annotate(root)
            replies = root / "answers" / "b101.tsv"
            text = replies.read_text(encoding="utf-8").splitlines(keepends=True)
            replies.write_text("".join(reversed(text)), encoding="utf-8")
            with self.assertRaises(ValueError):
                collect(root, root / "extra", verify_only=True)
            packet = root / "b101.tsv"
            packet.write_bytes(packet.read_bytes().replace(b"cats", b"dogs"))
            with self.assertRaises(ValueError):
                verify(root)
