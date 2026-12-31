# ruff: file-ignore[pytest-unittest-assertion, pytest-unittest-raises-assertion]
"""Synthetic checks of anonymous assignment and scoring, with no corpus required."""

from __future__ import annotations

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING
from unittest.mock import patch

from ai.training.simple.reading import (
    exposure,
    generation,
    judgments,
    packets,
    readers,
    record,
    relation,
    votes,
)
from ai.training.simple.reading.corpus import Key, Reply, words
from ai.training.simple.reading.test_positions import SITE

if TYPE_CHECKING:
    from ai.training.simple.reading.packets import Answer, Trial


def event(i: int) -> generation.Event:
    """Simulate one repeated reply, a changed version and three shared copies."""
    source = words(f"plant {i} is a green tree in the east .")
    page = generation.Page(Key("dev", "same", i), source, source)
    group = {
        "paired": Reply.reference(words(f"plant {i} grows eastward .")),
        "target": Reply.reference(words("a repeated continuation .")),
        **dict.fromkeys(("base", "copy", "author"), Reply.reference(source)),
    }
    return generation.Event(page, 0, selected=True, replies=group)


def constant(view: str, trials: list[Trial], answer: Answer) -> votes.Panel:
    """Apply one fixed code to every synthetic option to test counting only."""
    packets.VIEWS[view].validate(answer)
    jobs = packets.assign(view, trials)
    replies = [dict.fromkeys((a.ticket for a in batch), answer) for batch in jobs]
    return votes.Panel.build(view, trials, jobs, replies)


class Blinding(unittest.TestCase):
    """Check that repeated replies neither leak controls nor inflate agreement."""

    def test_assignment(self) -> None:
        """A repeated flow display has two votes, with no duplicated exposures."""
        items = [event(i) for i in range(64)]
        for view, n in (("flow", 129), ("grounding", 192)):
            trials = [q.trial(view) for q in items]
            packets_a = packets.assign(view, trials)
            self.assertEqual(packets_a, packets.assign(view, list(reversed(trials))))
            self.assertEqual(sum(map(len, packets_a)), 2 * n)
            for batch in packets_a:
                articles = [k for option in batch for k, _ in option.articles()]
                self.assertEqual(len(articles), len(set(articles)))
                self.assertEqual(
                    len(batch), len({option.display[-3:] for option in batch})
                )
                for a in batch:
                    text = json.loads(a.encode(packets.VIEWS[view]))
                    self.assertEqual(
                        set(text), {"ticket", *packets.VIEWS[view].columns}
                    )

    def test_repetition(self) -> None:
        """Aggregate article counts and varying-source presentations separately."""
        items = [event(i) for i in range(64)]
        flow = constant("flow", [q.trial("flow") for q in items], ("2", "P"))
        source = constant(
            "grounding", [q.trial("grounding") for q in items], ("1", "0", "0", "S")
        )
        self.assertEqual((len(flow.unique), len(source.unique)), (129, 192))
        self.assertIn(("flow", "target", 64, 1, 64, 1, 64), list(flow.repetitions()))
        self.assertIn(
            ("grounding", "target", 64, 64, 1, 1, 64), list(source.repetitions())
        )
        self.assertIn(
            (
                "grounding",
                "all",
                "clean",
                "1",
                192,
                192,
                "1.000000",
                192,
                192,
                192,
                "1.000000",
            ),
            list(source.agreement()),
        )
        outputs = judgments.writing(items, flow, source)
        self.assertIn("different_0\tall\ttarget\t64\t1\t", outputs["writing"])
        self.assertIn(
            "different_0\tpaired\tbase\tclean\t64\t0\t0\t64\t0\t0",
            outputs["writing_changes"],
        )

    def test_reader_identity(self) -> None:
        """Use distinct opaque tasks for every packet regardless of view."""
        assignments = [
            q.key
            for part in ("test", "reserve")
            for q in readers.requests(part, list(packets.VIEWS))
        ]
        self.assertEqual(len(assignments), len(set(assignments)))
        self.assertTrue(all(len(key) == 12 and key.isalnum() for key in assignments))

    def test_invalid_codes(self) -> None:
        """Reject inconsistent combinations even when each letter would be legal."""
        for view, bad in (
            ("number", ("x",)),
            ("hidden", ("S", "T")),
            ("grounding", ("0", "1", "0", "E")),
            ("flow", ("2", "PX")),
        ):
            with self.assertRaises(ValueError):
                packets.VIEWS[view].validate(bad)
        with TemporaryDirectory() as d:
            path = Path(d) / "test.tsv"
            path.write_text("a\tS\nb\tC\n", encoding="utf-8")
            self.assertEqual(
                packets.parse(path, "number", ["a", "b"]), {"a": ("S",), "b": ("C",)}
            )
            with self.assertRaises(ValueError):
                packets.parse(path, "number", ["b", "a"])
            path.write_text("a\tS\na\tS\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                packets.parse(path, "number", ["a", "a"])

    def test_dispatch(self) -> None:
        """Run a complete invented packet through private assignment and public scoring."""
        with TemporaryDirectory() as path:
            base = Path(path)
            records = base / "data"
            invitations = base / "invites"
            public = base / "ratings"
            with (
                patch.object(packets, "DATA", records),
                patch.object(packets, "HERE", base),
                patch.object(readers, "DATA", records),
                patch.object(readers, "REQUESTS", invitations),
                patch.object(readers, "RATINGS", public),
            ):
                cases = [SITE.trial()]
                jobs = packets.output("dev", "number", cases)
                registration = public / "dev" / "number"
                filename = "packets.sha256"
                digest = (records / "dev" / "number" / filename).read_text(
                    encoding="utf-8"
                )
                record.save(registration / filename, digest)
                for i, batch in enumerate(jobs):
                    request = readers.Request("dev", "number", i)
                    request.issue(verify=False)
                    answer = invitations / request.key / "judgments.tsv"
                    record.save(answer, "".join(f"{q.ticket}\tU\n" for q in batch))
                readers.process("dev", ["number"], collect=True)
                panel = votes.Panel.load("dev", "number", cases)
                self.assertTrue(judgments.movement(panel.judgments[0])["missing_both"])
                (registration / "r00.tsv").write_text(
                    f"{jobs[0][0].ticket}\tS\n", encoding="utf-8"
                )
                with self.assertRaises(ValueError):
                    votes.Panel.load("dev", "number", cases)

    def test_record_changes(self) -> None:
        """Do not silently replace a recorded result or alter quoted text."""
        self.assertEqual(record.tsv("x y", [('"', 2)]), 'x\ty\n"\t2\n')
        with TemporaryDirectory() as d:
            path = Path(d) / "proof"
            record.save(path, "test")
            record.save(path, "test", verify=True)
            with self.assertRaises(ValueError):
                record.save(path, "changed")


class Outcomes(unittest.TestCase):
    """Require both judgments to support the exact observed measure."""

    def test_exchange(self) -> None:
        """Always supporting a marked value cannot pass the reversal."""
        trial = SITE.trial()
        panel = constant("number", [trial], ("S",))
        effects = judgments.movement(panel.judgments[0])
        self.assertTrue(effects["aligned_supports"])
        self.assertFalse(effects["all_four"])
        self.assertFalse(effects["all_six"])
        ideal = packets.Judgment(
            trial, {k: ((v,), (v,)) for k, v in judgments.IDEAL.items()}
        )
        self.assertTrue(judgments.movement(ideal)["all_six"])
        report = judgments.numbers([SITE], panel)
        self.assertIn("original_supported", report["number_changes"])

    def test_added_claim(self) -> None:
        """One unsupported addition disqualifies the strict supported verdict."""
        baseline = ("1", "0", "0", "E")
        second = ("1", "1", "0", "E")
        ratings = judgments.writing_quality(
            (("2", "P"), ("2", "P")), (baseline, second)
        )
        self.assertTrue(ratings["easier"])
        self.assertTrue(ratings["supported"])
        self.assertFalse(ratings["clean"])
        self.assertTrue(ratings["any_unsupported"])
        self.assertFalse(ratings["unsupported"])
        self.assertFalse(judgments.writing_quality(None, None)["clean"])

    def test_pass(self) -> None:
        """Two passes are a tie with no identical answer."""
        trial = packets.Trial(SITE.who, "test", {"a": None, "b": None})
        counts = judgments.paired(
            [packets.Judgment(trial, {"a": None, "b": None})],
            [{"a": {"ok": False}, "b": {"ok": False}}],
            "a",
            "b",
            "ok",
        )
        self.assertEqual(counts, (1, 0, 0, 0, 1, 0))

    def test_identity_and_kind(self) -> None:
        """Require a match in kind independently from unique referent evidence."""
        first = words("Name of the thing where the big green trees grow")
        second = words("Some other Name too where the leafy evergreen trees grow")
        self.assertEqual(
            relation.restrict(first)[:6], ("·", "·", "·", "·", "where", "·")
        )
        pair = relation.Pair(
            SITE.who,
            dict.fromkeys(relation.CANDIDATES, SITE.who),
            tied=False,
            query=first,
            answers={"hidden": second, "bag": tuple(reversed(second)), "pair": first},
        )
        panel = constant("visible", [pair.trial("visible")], ("D", "K"))
        result = judgments.subjects([pair], [panel])
        self.assertIn("visible\tsame\tall\thidden\t1\t0\t1\t0\t1", result["relation"])
        self.assertEqual(relation.geometry(("a", "a", "b"), ("a", "a", "b")).written, 2)
        self.assertEqual(
            relation.geometry(("a", "b", "c"), ("c", "b", "a")).reversed_order, 3
        )

    def test_exposure(self) -> None:
        """Require an uninterrupted occurrence with the original spacing and positions."""
        probes: set[tuple[str, ...]] = {
            ("green",),
            ("a", "green"),
            ("green", "door"),
            ("a", "green", "door"),
            (),
        }
        observed = exposure.occurrences(["a Green\n", "door .\n"], probes)
        self.assertEqual(observed, {("green",), ("a", "green")})

    def test_reply(self) -> None:
        """Distinguish a limit, an intentional stop and an abstention."""
        self.assertEqual(Reply.reference(("ok",) * 36).stop, "limit")
        self.assertEqual(Reply.decode("", "end"), Reply((), "end"))
        self.assertNotEqual(Reply.decode("", "pass"), Reply.decode("", "end"))
        with self.assertRaises(ValueError):
            Reply.decode("ok", "limit")
        with self.assertRaises(ValueError):
            Reply.decode("ok", "pass")


if __name__ == "__main__":
    unittest.main()
