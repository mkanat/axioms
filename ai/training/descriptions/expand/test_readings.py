# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Check hidden assignment, return decisions and reporting with made-up text."""

from __future__ import annotations

import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.descriptions.expand import cards, cycle, inputs, panel, readings


def fake() -> list[panel.Candidate]:
    """Invent paired titles without reading any of the experimental inputs."""
    data = []
    for i in range(panel.PROMPTS // 2):
        for kind in ("a", "b"):
            r = inputs.Request(
                f"{'A' if i % 2 else 'C'}{i}{kind}", ("small", kind), (str(i),)
            )
            for j in range(5):
                # In even numbered cases two writers supply the same display.
                words = (str(i), str(min(3 + i % 2, j)), kind)
                data.append(panel.Candidate(r, f"mode{j}", words, i, "end"))
    return [*data, *panel.controls()]


class TestBlind(unittest.TestCase):
    """Use separate ratings for both members of a contrast."""

    def test_packets(self) -> None:
        """One display per name and reader, two packets per distinct display."""
        samples = fake()
        packets = panel.distribute(samples)
        self.assertEqual(packets, panel.distribute(reversed(samples)))
        titles = set()
        counts: Counter[str] = Counter()
        for n, deck in packets.items():
            for code, text in deck.items():
                title = text.split("\t")[0]
                self.assertNotIn((n, title), titles)
                self.assertNotIn("mode", text)
                titles.add((n, title))
                counts[code] += 1
        self.assertEqual(set(counts.values()), {2})
        self.assertEqual(set(counts), {q.code() for q in samples})
        self.assertLess(len(counts), len(samples))

    def test_archive(self) -> None:
        """Recheck bytes and keys, including controls, before using a grade."""
        data = fake()
        packets = panel.distribute(data)
        with TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "assignment.tsv").write_text(panel.keyfile(data), encoding="utf-8")
            (root / "responses").mkdir()
            (root / "packets").mkdir()
            for n, deck in packets.items():
                (root / "packets" / f"{n}.tsv").write_text(
                    panel.show(deck), encoding="utf-8"
                )
                answers = "".join(f"{code}\t11S\n" for code in deck)
                (root / "responses" / f"{n}.tsv").write_text(answers, encoding="utf-8")
            archive = readings.package(root)
            scores = readings.unpack(archive, data, packets)
            self.assertEqual(set(scores.values()), {("11S", "11S")})
            readings.assess(root, data, scores)
            self.assertIn(
                "\t76\t76\t76", (root / "titles.tsv").read_text(encoding="utf-8")
            )
            with self.assertRaises(ValueError):
                readings.unpack(archive[:-4], data, packets)
            with self.assertRaises(ValueError):
                readings.unpack(archive, data[1:], packets)
            with self.assertRaises(ValueError):
                readings.unpack(archive.replace("11S", "11C"), data, packets)

    def test_accepted(self) -> None:
        """Both judgments are necessary for a pass."""
        sample = next(panel.controls())
        a = readings.Reading(sample, "11S", "11U")
        b = readings.Reading(sample._replace(state="pass"), "11S", "11S")
        counts = readings.Counts()
        counts.add(a)
        counts.add(b)
        self.assertEqual((counts.passed, counts.one, counts.two), (0, 1, 0))
        self.assertEqual((counts.unsupported_any, counts.no_answer), (1, 1))

    def test_return(self) -> None:
        """A shared origin and a direct substring are distinct from a return."""
        p = cards.Answer("1", 2, "limit", ("in", "town"))
        q = cycle.Question(
            1,
            [],
            ("big", "village"),
            ("x", "y"),
            {
                "plain": cycle.Reply(p, frozenset({9})),
                "reciprocal": cycle.Reply(
                    p._replace(tokens=("big", "city")), frozenset({2})
                ),
            },
        )
        evidence = {
            (a, b): cycle.Recovery(1, "end", q.d if a == "reciprocal" else p.tokens)
            for a in q.offers
            for b in cycle.RULES
        }
        first = cycle.votes(q, evidence, "plain")
        self.assertEqual(first["direct"], "plain")
        self.assertEqual(first["independent"], "reciprocal")
        evidence[("reciprocal", "repeated")] = cycle.Recovery(2, "end", q.d)
        self.assertEqual(cycle.votes(q, evidence, "plain")["independent"], "plain")
        self.assertEqual(cycle.votes(q, evidence, "plain")["repeated"], "reciprocal")
        evidence[("reciprocal", "repeated")] = cycle.Recovery(3, "limit", q.d)
        self.assertEqual(cycle.votes(q, evidence, "plain")["repeated"], "plain")


if __name__ == "__main__":
    unittest.main()
