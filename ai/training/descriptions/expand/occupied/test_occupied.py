# ruff: file-ignore[pytest-unittest-assertion,pytest-unittest-raises-assertion]
"""Verify occupied positions and assignment on hand-built data."""

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.descriptions.expand import inputs, panel
from ai.training.descriptions.expand.occupied import learn, score, surfaces


class TestAlternatives(unittest.TestCase):
    """Check one-position changes and boundaries crossing the first election."""

    def test_family(self) -> None:
        """Connected alternatives can permit a complete overlap or just the last position."""
        phrases = (("u", "x"), ("u", "y"), ("v", "y"), ("v",), ("u",), ("z", "k"))
        graph = learn.Occupants(
            {q: learn.Evidence(i + 3, i) for i, q in enumerate(phrases)}
        )
        c = phrases[0]
        self.assertEqual(set(graph.family(c)), set(phrases[:3]))
        self.assertEqual(graph.propose(c, ("x", "p"))["same"], ("u",))
        self.assertEqual(graph.propose(c, ("y", "p"))["same"], c)
        self.assertEqual(graph.propose(c, ("y", "p"))["occupied"], ("u",))
        self.assertEqual(graph.propose(c, ("v", "y", "p"))["family"], ())
        self.assertEqual(graph.propose(c, ("v", "p"))["family"], c)
        self.assertEqual(graph.propose(c, ("v", "p"))["occupied"], ())
        self.assertEqual(graph.propose(c, ("z", "k", "p"))["occupied"], c)
        self.assertEqual(graph.propose(c, ("y",))["occupied"], c)

    def test_archive(self) -> None:
        """Reject altered replies, changed proposal keys and missing reader packets."""
        samples = list(panel.controls())
        for num in range(5):
            for version in ("a", "b"):
                title = (f"t{num}",)
                r = inputs.Request(f"f{num}{version}", ("note", version), title)
                for name in learn.METHODS:
                    samples.append(
                        panel.Candidate(r, name, (*title, name, version), 3, "end")
                    )
        with TemporaryDirectory() as temp:
            path = Path(temp)
            surfaces.write(path, samples)
            for n in surfaces.packet_names():
                q = (path / "packets" / f"{n}.tsv").read_text(encoding="utf-8")
                cards = [line.split("\t") for line in q.splitlines()]
                self.assertEqual(len(cards), len({a[1] for a in cards}))
                (path / "responses" / f"{n}.tsv").write_text(
                    "".join(a[0] + "\t11S\n" for a in cards), encoding="utf-8"
                )
            archive = score.collect(path)
            votes = score.unpack(samples, archive)
            self.assertEqual(set(votes.values()), {("11S", "11S")})
            with self.assertRaises(ValueError):
                score.unpack(samples, archive.replace("11S", "XXS"))
            with self.assertRaises(ValueError):
                score.unpack(samples[:-1], archive)
            with self.assertRaises(ValueError):
                score.unpack(samples, archive.rsplit("\n", 2)[0])


if __name__ == "__main__":
    unittest.main()
